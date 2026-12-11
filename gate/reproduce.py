#!/usr/bin/env python3
"""The Wave 6 reproduction gate for the 5G exemplar.

Runs the whole chain from published artefacts alone, per the reproducibility
protocol: corpus generation, compilation, lint, registry publication with
provenance verification, conformance of the compiled document, governed
execution in the harness, and the shadow evaluation. Prints the gate report.

The gate reports STEWARD-RUN: the Wave 6 exit condition (a pilot migrated by
a team other than the programme stewards) is not yet met, and this report
says so rather than implying it.

Exit 0 with GATE PASS, 1 otherwise.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXAMPLES_HOME = HERE.parent
AOP_HOME = EXAMPLES_HOME.parent
TOOLKIT_HOME = AOP_HOME / "aop-toolkit"
EVAL_HOME = AOP_HOME / "aop-evaluation"
CONF_HOME = AOP_HOME / "aop-conformance"
REGISTRY_HOME = AOP_HOME / "aop-registry"
HARNESS_HOME = AOP_HOME / "aop-reference-harness"

sys.path.insert(0, str(EVAL_HOME))
sys.path.insert(0, str(REGISTRY_HOME))
sys.path.insert(0, str(HARNESS_HOME))

from aop_evaluation.shadow import shadow_evaluate, compare_with_baseline          # noqa: E402
from aop_evaluation.metrics import baseline                                       # noqa: E402
from aop_harness.agent import ScriptedAgent                                       # noqa: E402
from aop_harness.caserecord import CaseRecordStore                                # noqa: E402
from aop_harness.runtime import Runtime                                           # noqa: E402
from aop_registry.catalogue import Registry                                       # noqa: E402

MANDATORY_FIELDS = ["inputs", "context_snapshot", "rule", "provenance", "decision", "approver", "outcome"]


def run(cmd, cwd=None):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)


def main() -> int:
    report: list[tuple[str, bool, str]] = []
    work = tempfile.mkdtemp(prefix="aop-wave6-gate-")
    cases = EXAMPLES_HOME / "corpus" / "ran-anomaly-cases.jsonl"
    compiled = EXAMPLES_HOME / "compiled" / "AP-RAN-014-v022.json"
    record_path = Path(work) / "case-record.jsonl"

    # 1. Corpus regeneration is deterministic.
    result = run([sys.executable, "corpus/generate_ran_cases.py", "--out", str(Path(work) / "regen.jsonl")], cwd=str(EXAMPLES_HOME))
    same = result.returncode == 0 and (Path(work) / "regen.jsonl").read_bytes() == cases.read_bytes()
    report.append(("corpus: regeneration is deterministic (45 cases)", same, result.stdout.strip() or result.stderr.strip()[:100]))

    # 2. Compile.
    result = run([sys.executable, "-m", "aop_toolkit", "compile",
                  "--sop", str(EXAMPLES_HOME / "sop/rb-ran-014.md"),
                  "--cases", str(cases),
                  "--manifest", str(EXAMPLES_HOME / "manifests/ran-anomaly.json"),
                  "--version", "v0.2.2", "--out", str(compiled)], cwd=str(TOOLKIT_HOME))
    ok = result.returncode == 0 and compiled.exists()
    if ok:
        built = json.loads(compiled.read_text())
        ok = built.get("version") == "v0.2.2" and built.get("provenance", {}).get("source_sop") == "ran-anomaly-management/RB-RAN-014@v8" and not built.get("provenance", {}).get("policy_conflicts")
    if ok:
        lifecycle = built.get("lifecycle", {})
        ok = (lifecycle.get("specification_status") == "draft"
              and lifecycle.get("release_status") == "not-released"
              and lifecycle.get("operational_applicability") == "not-effective")
    report.append(("compile: SOP v8 + ratified manifest -> AP-RAN-014@v0.2.2 without policy conflicts; remains draft/not-released/not-effective", ok, result.stderr.strip()[:100]))

    # 3. Lint.
    result = run([sys.executable, "-m", "aop_toolkit", "lint", str(compiled)], cwd=str(TOOLKIT_HOME))
    report.append(("lint: validates against aop-spec schema and clauses", result.returncode == 0, (result.stdout + "\\n" + result.stderr).strip()))

    # 4. Registry: publish, resolve, verify provenance.
    registry = Registry(Path(work) / "registry")
    entry = registry.publish(str(compiled))
    chain = registry.provenance_chain(entry["ref"], str(cases))
    report.append(("registry: published %s, provenance chain holds" % entry["ref"], chain["holds"], json.dumps(chain["derived_from"])))

    # 5. Conformance of the compiled document.
    result = run([sys.executable, "-m", "aop_conformance", "documents", str(compiled)], cwd=str(CONF_HOME))
    report.append(("conformance: profile AOP-DOC-1 on the compiled AOP", result.returncode == 0, (result.stdout + "\\n" + result.stderr).strip()))

    # 6. Governed execution.
    aop = json.loads(compiled.read_text())
    routes = aop.get("coordination", {}).get("escalation_routes", [])
    route_roles = {r.get("target_role") for r in routes}
    governance_ok = route_roles == {"ran-operations-engineer"} and "on-call-ran-engineer" not in json.dumps(aop.get("coordination", {}))
    report.append(("governance: canonical R1 recipient only; no on-call substitute route", governance_ok, json.dumps(sorted(route_roles))))
    runtime = Runtime(aop, str(record_path))
    agent = ScriptedAgent()
    case_list = [json.loads(l) for l in cases.read_text().splitlines() if l.strip()]
    persistent_cases = [c for c in case_list if c.get("context", {}).get("anomaly_persistence_min", 0) >= 45]
    from aop_harness.guardrail import Guardrail
    guardrail = Guardrail(aop)
    boundary_checks = []
    for case in persistent_cases:
        variant, _ = guardrail.match_variant(case.get("context", {}))
        handoff = guardrail.authorise(variant, "handoff-anomaly", case.get("context", {}))
        dispatch = guardrail.authorise(variant, "dispatch-field-crew", case.get("context", {}))
        boundary_checks.append(handoff["decision"] == "execute" and dispatch["decision"] == "prohibit")
    report.append(("G1 boundary: persistence handoff autonomous; field dispatch prohibited", bool(persistent_cases) and all(boundary_checks), "%d persistent cases checked" % len(persistent_cases)))
    for case in case_list:
        runtime.run_case(case, agent)
    stats = dict(runtime.stats)
    store = CaseRecordStore(str(record_path))
    entries = store.read_all()
    incomplete = [e["seq"] for e in entries if any(f not in e for f in MANDATORY_FIELDS)]
    intact, _ = store.verify_chain()
    report.append(("harness: %d cases executed under the guardrail" % len(case_list), stats["runs"] == len(case_list), json.dumps(stats)))
    report.append(("case record: complete fields, chain intact", not incomplete and intact, "%d entries" % len(entries)))

    # 7. Shadow evaluation against the human baseline.
    bl = baseline(case_list)
    shadow = shadow_evaluate(str(compiled), str(cases), str(HARNESS_HOME))
    reading = compare_with_baseline(shadow, bl)
    report.append(("shadow: report bound to AP-RAN-014@v0.2.2", shadow.get("metrics", {}).get("aop") == "ran-anomaly-management/AP-RAN-014@v0.2.2", str(shadow.get("metrics", {}).get("aop"))))
    report.append(("shadow: full 45-case corpus", shadow.get("metrics", {}).get("cases") == len(case_list) == 45, "%d cases" % shadow.get("metrics", {}).get("cases", 0)))
    report.append(("shadow: no authority violations", len(shadow["authority_violations"]) == 0, "%d violations" % len(shadow["authority_violations"])))
    report.append(("shadow: R1 only as approval recipient", shadow["approver_roles"] == ["ran-operations-engineer"], json.dumps(shadow["approver_roles"])))
    report.append(("shadow: ratified P1 deltas are separately identified", len(shadow.get("authorized_deltas", [])) == 10 and all(x.get("governance_reference") == "aop-governance/ADR-0014" for x in shadow.get("authorized_deltas", [])), "%d authorised deltas" % len(shadow.get("authorized_deltas", []))))
    report.append(("shadow: agreement %s against the human baseline (band 0.85)" % shadow["agreement_rate"],
                   reading["within_band"],
                   "violations %d, conservative deviations %d" % (len(shadow["authority_violations"]), len(shadow["conservative_deviations"]))))

    # Save the shadow report with the published reports.
    out = EXAMPLES_HOME / "reports" / "shadow-latest.json"
    out.write_text(json.dumps(shadow, indent=2) + "\n")

    # 8. The honest status line.
    passed = all(ok for _, ok, _ in report)
    print("WAVE 6 REPRODUCTION GATE: 5G RAN ANOMALY MANAGEMENT EXEMPLAR")
    print("=" * 72)
    for name, ok, detail in report:
        print("%s  %s" % ("PASS" if ok else "FAIL", name))
        if detail:
            print("      %s" % detail[:500])
    print("=" * 72)
    print("STATUS: STEWARD-RUN. The Wave 6 exit condition (a pilot migrated by")
    print("a team other than the programme stewards) is not yet met; this")
    print("demonstration claims rule fidelity and mechanism correctness, not")
    print("adoption or live performance.")
    print("EVIDENCE BINDING: %s; source SOP %s; %d cases; %d shadow comparisons; %d conservative deviations; %d separately authorised deltas." % (aop.get("aop", "unknown") + "@" + aop.get("version", "unknown"), aop.get("provenance", {}).get("source_sop", "unknown"), len(case_list), shadow.get("metrics", {}).get("comparisons", len(shadow.get("metrics", {}).get("per_case", []))), len(shadow.get("conservative_deviations", [])), len(shadow.get("authorized_deltas", []))))
    print("GATE %s" % ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
