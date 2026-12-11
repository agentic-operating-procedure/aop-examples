#!/usr/bin/env python3
"""Fail closed when published narrative and generated RAN evidence drift."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "compiled" / "AP-RAN-014-v022.json"
REPORT = ROOT / "reports" / "shadow-latest.json"
README = (ROOT / "README.md").read_text()
WALKTHROUGH = (ROOT / "docs" / "aop-5g-anomaly-management-walkthrough-examples-scope.md").read_text()

def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("PUBLICATION CHECK FAIL: " + message)

aop = json.loads(DATA.read_text())
report = json.loads(REPORT.read_text())
metrics = report

require(aop.get("version") == "v0.2.2", "compiled AOP is not v0.2.2")
require(aop.get("provenance", {}).get("source_sop") == "ran-anomaly-management/RB-RAN-014@v8",
        "compiled AOP is not bound to SOP v8")
lifecycle = aop.get("lifecycle", {})
require(lifecycle.get("specification_status") == "draft", "compiled AOP must remain draft")
require(lifecycle.get("release_status") == "not-released", "compiled AOP must remain not released")
require(lifecycle.get("operational_applicability") == "not-effective",
        "compiled AOP must remain not effective")

require(metrics.get("aop") == "ran-anomaly-management/AP-RAN-014@v0.2.2",
        "shadow report is not bound to compiled AOP v0.2.2")
require(metrics.get("cases") == 45, "shadow report must cover the 45-case synthetic corpus")\nrequire(metrics.get("comparisons") == 255, "shadow report must contain the reviewed 255 per-action comparisons")
require(metrics.get("claim_class") == "rule-fidelity", "current claim class must be rule-fidelity")
require(report.get("approver_roles") == ["ran-operations-engineer"],
        "shadow report must name only the canonical R1 receiving role")
require(len(report.get("authority_violations", [])) == 0, "shadow report contains authority violations")
require(len(report.get("conservative_deviations", [])) == 15,
        "shadow report no longer matches the reviewed 15 conservative deviations")
authorized = report.get("authorized_deltas", [])
require(len(authorized) == 10, "the 10 G1-authorized deltas must be reported separately")
require(all(x.get("governance_reference") == "aop-governance/ADR-0014" for x in authorized),
        "authorized deltas must cite ADR-0014")

for label, document in (("README", README), ("walkthrough", WALKTHROUGH)):
    for token in ("RB-RAN-014@v8", "AP-RAN-014@v0.2.2", "ADR-0014",
                  "15 conservative deviations", "10 G1-authorized deltas"):
        require(token in document, f"{label} is missing current evidence marker: {token}")
    require("RB-RAN-014@v7" not in document, f"{label} contains stale SOP v7 current-state claim")
    require("AP-RAN-014@v0.1.0" not in document, f"{label} contains stale AOP v0.1.0 claim")

require("not evidence for the current v0.2.2 build" in WALKTHROUGH,
        "walkthrough must separate historical held-out results from v0.2.2")
require("not evidence for the current v0.2.2 build" in README,
        "README must separate historical held-out results from v0.2.2")

print("PUBLICATION CHECK PASS: SOP v8, ADR-0014, compiled v0.2.2, lifecycle, report cohort and narrative agree.")
print("SHADOW EVIDENCE: %d cases, %d comparisons, %d conservative deviations, %d separately authorised deltas." % (
    metrics.get("cases", 0), metrics.get("comparisons", 0),
    len(report.get("conservative_deviations", [])), len(authorized)))
