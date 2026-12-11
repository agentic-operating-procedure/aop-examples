# AOP Examples

`aop-examples` is the single authority for complete worked demonstrations: a procedure taken end to end from a classic SOP through compilation to governed, audited agent execution, reproducible from the published artefacts alone.

| Field | Value |
|---|---|
| Authority | The complete, reproducible demonstration |
| Tier | Adoption |
| Landing wave | 6 |
| Version | 0.4.0 |
| Status | Stable |
| Licence | Apache-2.0 |

## What this repository owns

- The worked exemplar: **5G RAN anomaly management**, the directed scenario. A telecom service provider managing a complex 5G mobile network, with human operators and AI agents working mobile network anomaly management together.
- The reproduction gate (`gate/reproduce.py`): the whole chain, from corpus regeneration to the shadow report, in one command.
- The DEA catalog contribution drafts (`contributions/`): the process contribution for RAN anomaly management (no canonical record exists yet) and two metric contribution drafts (MTTR-p50, first-pass resolution), prepared for lodging with `technehub-labs/dea-catalog-business-processes` and `dea-catalog-metrics`.

## What this repository does not own

- Any reusable component, which belongs upstream: the toolchain (`aop-toolkit`), the runtime (`aop-reference-harness`), the substrate semantics (`aop-context-graph`), the evaluation method (`aop-evaluation`).

## Status, stated plainly

**Steward-run.** The Wave 6 exit condition, a pilot migrated by a team other than the programme stewards, is not yet met. The demonstration claims rule fidelity and mechanism correctness; it does not claim adoption or live performance. The observation corpus is synthetic and deterministic.

The current source chain is SOP `RB-RAN-014@v8`, governance decision `aop-governance/ADR-0014`, and compiled AOP `ran-anomaly-management/AP-RAN-014@v0.2.2`. The compiled document remains **draft, not released and not effective**. Its reproduction evidence is steward-run and must not be interpreted as approval for live operational use.

## The exemplar at a glance

| Stage | Current, version-bound result |
|---|---|
| Classic SOP | `RB-RAN-014@v8`; governed human handoff replaces direct on-call engagement |
| Governance | `ADR-0014` ratifies P1 + R1: autonomous preparation and filing of the evidence-backed handoff to `ran-operations-engineer`; field dispatch remains prohibited at the 45-minute persistence boundary |
| Observed corpus | 45 deterministic synthetic cases across five profiles; the documented corridor holds for 23 of 45 cases |
| Compiled AOP | `ran-anomaly-management/AP-RAN-014@v0.2.2`; five observed variants; source SOP v8; no policy conflicts; draft / not released / not effective |
| Governed execution | 45 cases; 250 actions; 10 approval decisions; 10 prohibited actions; complete case records with an intact hash chain |
| Shadow evaluation | Bound to `AP-RAN-014@v0.2.2`; 255 per-action comparisons; agreement 1.0; zero authority violations; 15 conservative deviations; 10 G1-authorized deltas reported separately |
| Human baseline | MTTR-p50 35 min, first-pass resolution 0.889, escalation precision 1.0 |
| Metric bindings | Five canonical `dea:metric-*` references; the process contribution is accepted and awaits canonical entity assignment; no operational improvement claim is made |

The 15 conservative deviations are not authority violations. They identify cases where the agent's disposition is more restrictive than the human baseline. The 10 G1-authorized deltas are separately classified under `ADR-0014`; they must not be counted as unapproved policy violations.

The earlier held-out cohort exercise at `AP-RAN-014@v0.2.0` / `v0.2.1` is a separate historical evaluation. Its 33-development / 12-held-out result is not evidence for the current v0.2.2 build. The current v0.2.2 reproduction uses the full 45-case synthetic corpus and is a rule-fidelity demonstration, not a held-out generalisation claim.

## Reproduce

```
python3 gate/reproduce.py
```

The gate regenerates the compiled AOP and shadow report, checks specification lint and conformance, verifies registry provenance, exercises the authority boundary, and validates the execution record. The GitHub Actions workflow publishes the generated v0.2.2 AOP and report through a reviewable pull request after a successful main-branch reproduction.

## Documents

| Document | Scope |
|---|---|
| [The 5G walkthrough](./docs/aop-5g-anomaly-management-walkthrough-examples-scope.md) | The complete narrated walkthrough across all six playbook stages |
