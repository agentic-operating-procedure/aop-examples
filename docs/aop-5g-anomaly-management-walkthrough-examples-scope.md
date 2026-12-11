# Walkthrough: 5G RAN Anomaly Management, from Classic SOP to Governed Agents (Examples Scope)

The complete worked demonstration of the six-stage playbook (see `aop-adoption`) in the directed scenario: a telecom service provider managing a complex 5G mobile network, with human operators and AI agents working mobile network anomaly management together, converting a classic SOP into an AOP and evaluating its dispositions against a human baseline.

**Current source chain:** SOP `RB-RAN-014@v8`, governance decision `aop-governance/ADR-0014`, compiled AOP `ran-anomaly-management/AP-RAN-014@v0.2.2`.

**Status: steward-run.** The Wave 6 exit condition requires a pilot migrated by a team other than the programme stewards. Until that occurs, this demonstration claims rule fidelity and mechanism correctness, not adoption or live operational performance. The compiled v0.2.2 document remains draft, not released and not effective.

**The corpus is synthetic.** The 45 cases are generated deterministically by `corpus/generate_ran_cases.py` under a declared profile mix. The demonstration proves that the source-to-evidence chain runs and that its results are reproducible. It does not establish performance on a live 5G network.

## 1. The scenario and source procedure

A 5G radio access network generates cell-level anomalies: KPI degradation, cell outages, hardware suspicions and persistent faults. The current source procedure, `RB-RAN-014@v8`, defines the operational steps:

- validate the alarm;
- classify the anomaly;
- run the KPI diagnostic;
- restart the affected cell when the observed degradation is within the autonomous bound;
- notify the NOC where the applicable rule permits;
- prepare and file a governed handoff when the persistence boundary is reached;
- dispatch field resources only where the action is approval-required and the governing rule permits it.

The operating cast includes `noc-ai-agent`, `noc-analyst` and `ran-operations-engineer`. The receiving RAN operations engineer owns the decision after a governed handoff. The agent does not page or directly engage an on-call engineer.

## 2. Stage 1 to 3: decomposition, grounding and disposition

The procedure family is `ran-anomaly-management`. The source SOP is pinned at v8. The enterprise process catalog has no canonical record for RAN anomaly management, so the gap is declared and the contribution draft remains in `contributions/`.

The deterministic observation corpus contains 45 cases across five profiles. The documented corridor holds for 23 of 45 cases; the other 22 demonstrate why a linear happy path is not a sufficient operating model.

The governance boundary is explicit:

- A cell restart within the observed degradation bound is autonomous.
- A high-severity or hardware-related field dispatch requires human approval where the relevant rule permits dispatch.
- Where KPI degradation exceeds 30 percent with an active outage, the NOC notification and dispatch path is approval-required.
- At or beyond 45 minutes of anomaly persistence, field dispatch is prohibited. The agent may autonomously prepare and file the governed `handoff-anomaly` request with its required evidence bundle.
- The canonical receiving role is `ran-operations-engineer`. Resolving the individual duty-roster recipient remains an external controlled-routing responsibility.
- If the recipient cannot be resolved, the handoff is not acknowledged, or required evidence is incomplete, the agent records an unresolved handoff and stops. It must not substitute a recipient, dispatch resources or contact on-call staff.

These boundaries implement the P1 + R1 decision ratified in `ADR-0014`. The decision authorises source reconciliation; it does not declare the compiled AOP released, effective or approved for live use.

## 3. Stage 4: compilation

The reproduction gate compiles the current SOP and manifest as follows:

```sh
python3 -m aop_toolkit compile \
  --sop sop/rb-ran-014.md \
  --cases corpus/ran-anomaly-cases.jsonl \
  --manifest manifests/ran-anomaly.json \
  --version v0.2.2 \
  --out compiled/AP-RAN-014-v022.json

python3 -m aop_toolkit lint compiled/AP-RAN-014-v022.json
```

The resulting `ran-anomaly-management/AP-RAN-014@v0.2.2` carries five observed variants and provenance-backed decision rules. The reproduction gate verifies that the source SOP is v8, the P1 + R1 persistence boundary is represented without policy conflicts, the canonical recipient is used, and no on-call substitute route remains.

## 4. Stage 5: governed execution

The compiled AOP is exercised in the reference harness against the 45-case synthetic corpus. The latest successful reproduction reports:

| Execution measure | Result |
|---|---:|
| Cases run | 45 |
| Actions executed | 250 |
| Approval decisions | 10 |
| Prohibited actions | 10 |
| Unresolved fail-closed cases | 0 |
| Duplicate deliveries answered | 5 |

The harness verifies the persistent-anomaly boundary directly: governed handoff preparation is authorised, while field dispatch is prohibited. It also verifies that approval routing uses `ran-operations-engineer` only. The case-record check confirms the mandatory fields are present and the hash chain is intact.

These are deterministic harness results from synthetic cases. They are not observed live-network outcomes.

## 5. Stage 6: verification

The latest successful shadow reproduction is bound to `AP-RAN-014@v0.2.2` and the 45-case synthetic corpus:

| Measure | Result |
|---|---:|
| Per-action comparisons | 255 |\n| Agreement against the human baseline | 1.0 |
| Authority violations | 0 |
| Conservative deviations | 15 |
| G1-authorized deltas, separately identified | 10 |
| Claim class | Rule fidelity |

The 15 conservative deviations are cases where the agent is more restrictive than the human baseline. They are not authority violations. The 10 G1-authorized deltas are classified separately and tied to `aop-governance/ADR-0014`; they must not be conflated with unapproved deviations.

The human baseline computed from the synthetic corpus is MTTR-p50 35 minutes, first-pass resolution 0.889 and escalation precision 1.0. Agreement against this baseline demonstrates rule fidelity on the generated corpus. It does not show that an AOP improves operational performance. Any improvement claim requires a prospective adoption pilot with independently collected operational evidence.

## 6. Metrics and business value

The value measurement is wired, and its honest state is declared:

- **Bound now:** mean time to detect (`dea:metric-mean-time-to-detect`), cell outage rate (`dea:metric-cell-outage-rate`), AI incident escalation compliance (`dea:metric-ai-incident-escalation-compliance`).
- **Canonical metric references:** MTTR-p50 for RAN anomalies and first-pass anomaly resolution bind to `dea:metric-mttr-anomaly-p50-ran-operations` and `dea:metric-first-pass-anomaly-resolution-ran-operations`. Five of five declared metric bindings now reference canonical records.
- **Process contribution:** accepted and merged; canonical entity assignment remains pending the catalog maintainer's reclassification.
- **Baseline:** the corpus's human values are the reference baseline for a future pilot.
- **Improvement claim:** deliberately absent. The fixture chain demonstrates parity of dispositions, not improvement. A pilot must measure the delta on live operations against the declared baseline.

## 6a. Historical held-out cohort exercise (2026-11-06)

This is a distinct earlier evaluation, not evidence for the current v0.2.2 build. The CR-014 protocol's first exercise on this exemplar split the synthetic corpus deterministically (seed `ran-cohort-2026-11`, 25 percent held out): 33 development cases and 12 held-out cases, with every rule family present in the development cohort. The development-only AOP was `AP-RAN-014@v0.2.0`; a later origin-tagged rerun used `AP-RAN-014@v0.2.1`.

| Historical run | Cohort | Agreement | Authority violations | Claim class |
|---|---|---:|---:|---|
| Development | 33 cases | 1.0 | 0 | Rule fidelity |
| Held-out | 12 cases | 1.0 | 0 | Generalisation on held-out synthetic cases |

The held-out cases did not feed the development compile. However, they came from the same deterministic synthetic generator, not live 5G traffic. This is a historical protocol exercise and must remain version-bound to v0.2.0 / v0.2.1. It must not be presented as a held-out evaluation of v0.2.2.

## 6b. Origin tagging and reservoir (2026-11-06)

The corpus carries case origin (CG-S15): all 45 cases model the human-operated era and are tagged `human`. The generator's `--agent-fraction` flag produces a post-deployment corpus, and the evaluation demonstrates loop-hygiene machinery on it: a 30 percent agent-origin corpus yields a baseline computed from the 32 human-origin cases only, with the 13 agent-origin cases excluded and the exclusion reported in the corpus-quality block. This remains a synthetic methodology exercise, not operational evidence.

## 6c. Metric references close (2026-11-07)

The two lodged metric records were published by the metrics catalog with the proposed identifiers (PR #17, merged), and the manifest's declared gaps became canonical references (NM-INT-5). Five of the five declared metric bindings now reference canonical records; none remain as metric gaps. The process contribution was accepted (business-processes PR #233, merged) and awaits the catalog maintainer's reclassification that promotes a contribution to a canonical `processes:process-*` entity.

## 7. Reproduce

```sh
python3 gate/reproduce.py
```

The gate runs corpus regeneration, compilation, lint, registry publication with provenance verification, conformance of the compiled document, governed execution, and shadow evaluation. A successful main-branch run opens a reviewable pull request containing the generated compiled AOP and version-bound shadow report. Those generated artefacts, rather than an unverified narrative copy, are the evidence inputs for downstream consumers.
