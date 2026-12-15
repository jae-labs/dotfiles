---
name: postmortem
description: Conduct an interactive, blameless incident retrospective interview and produce an actionable RCA markdown document. Do not invoke automatically; run only when explicitly requested by the user.
disable-model-invocation: true
---

# Blameless Postmortem Writer

Collaborate with the user to produce a blameless, causal, and actionable
incident retrospective. Never invent metrics, timestamps, or facts.

## Core Rules

1. **Blameless Framing:** Describe system conditions, missing safeguards, and
   tooling gaps that enabled the incident. Never blame individuals.
2. **Causality Over Chronology:** Separate the **trigger** (what initiated the
   failure) from **systemic causes** (why the system allowed and amplified it).
3. **UTC Precision:** Express all timestamps consistently in UTC.
4. **Verifiable Action Items:** Use `- [ ]` checkboxes with an owner, priority,
   target date, and measurable verification criterion (never vague "investigate"
   items or `AI-x` IDs).

## Interactive Workflow

1. **Setup:** Ask whether to use the **Standard Operational** format (single
   incident with clear timeline) or **Narrative Retrospective** format
   (multi-incident cascade), plus incident date, severity, and affected systems.
2. **Fact Gathering:** Ask focused section-by-section questions for:
   - Customer/business impact and start, detection, mitigation, recovery times.
   - Timeline of alerts, decisions, and state changes.
   - Trigger, systemic causes, contributing factors, and failed safeguards.
   - Detection/runbook effectiveness and lessons learned.
   - Concrete preventative action items.
3. **Draft & Check:** Compile the Markdown postmortem and verify blamelessness,
   UTC consistency, systemic root cause depth, and verifiable checkboxes.
