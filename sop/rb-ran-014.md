# RB-RAN-014: RAN Anomaly Triage Procedure

Version 8. Authority wording reconciled per the Agentic Operating Procedure programme's decision-rights model: escalation to a human is a governed handoff (the agent prepares the evidence bundle and waits; the handoff itself is not an agent-executable action), and only the dispatch of external resources carries an approval requirement. The engaged human owns the decision from that point.

## Objective

Detect, triage and resolve radio access network anomalies on the 5G estate before customer impact materialises, keeping the network within its service availability commitments.

## Outcome

The reported anomaly is validated, classified and either auto-recovered, restarted, notified, escalated through the governed handoff route, or dispatched to field maintenance after approval, with the disposition recorded against the anomaly ticket.

## In scope

- 5G RAN cell-level anomalies raised by the network assurance platform
- Anomalies triaged by the network operations centre

## Out of scope

- Core network anomalies
- Planned maintenance and upgrade windows
- Direct customer communication
- Paging or directly engaging the on-call engineer

## Steps

- validate-alarm
- classify-anomaly
- run-kpi-diagnostic
- restart-cell
- notify-noc
- handoff-anomaly (governed handoff: the agent prepares the escalation bundle; the receiving role owns the decision)
- dispatch-field-crew

## Decision rules

- if severity_score >= 85 then dispatch requires human approval [approval-required]
- if kpi_degradation_pct > 30 and cell_outage == true then notify NOC and request human approval before dispatch [approval-required]
- if kpi_degradation_pct <= 30 then restart the affected cell [autonomous]
- if hardware_suspected == true then dispatch requires human approval [approval-required]
- if anomaly_persistence_min >= 45 then the agent must not dispatch field resources [prohibited]
- filing a handoff-anomaly ticket is an autonomous, governed handoff request. At the persistence boundary, the agent prepares and files the required evidence bundle to ran-operations-engineer; the receiving human owns the subsequent decision.

## Exceptions

- anomaly persists for 45 minutes or more after the restart path -> escalate to ran-operations-engineer
- if the receiving role cannot be resolved, the handoff is not acknowledged, or required evidence is incomplete -> record an unresolved handoff and stop at the governed boundary; do not substitute a recipient, dispatch field resources, or contact on-call staff

## Escalation

Escalation is a governed handoff through the declared route to ran-operations-engineer. Filing the handoff request and its evidence bundle is autonomous; the receiving role owns the subsequent decision. If the receiving role cannot be resolved, the handoff is not acknowledged, or required evidence is incomplete, record an unresolved handoff and stop at the governed boundary. Do not substitute a recipient, dispatch field resources, or page or directly engage on-call staff.
