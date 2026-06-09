---
name: ke-gap-detector
description: "Use when analyzing research coverage to find missing information. Identifies gaps in evidence, missing aspects, and areas needing additional research. Part of knowledge-engine quality assurance."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [gap-analysis, coverage, quality, knowledge-engine]
    related_skills: [knowledge-engine, ke-research-loop, ke-evidence-validator]
---

# Knowledge Engine — Gap Detector

Analyzes research coverage to identify missing information, shallow areas, and aspects that need additional investigation. Acts as the quality checkpoint between research and synthesis.

## When to Use

- After research loop completes (balanced+ modes)
- Before synthesis begins
- When autonomous mode needs to assess if confidence threshold is met

**Don't use for:**
- fast mode (gap detection is skipped)
- Topics with complete evidence coverage

## Workflow

### Input

```
research_questions: list        # Original questions from planner
evidence_artifacts: list        # Evidence collected in research loop
mode: string                    # Current execution mode
```

### Process

1. **Coverage Analysis** — Map evidence to questions. Which questions have evidence? Which don't?
2. **Depth Analysis** — For questions with evidence, is it sufficient? Or shallow?
3. **Currency Analysis** — Is the evidence current? Or potentially outdated?
4. **Source Diversity** — Is critical evidence from only one source?
5. **Gap Classification** — Categorize each gap by type and criticality
6. **Recommendation** — For each gap, recommend action (research more, mark as open, accept limitation)

### Output

```
gaps: list                      # Identified gaps
each gap:
  question_id: string           # Which question has the gap
  gap_type: string              # coverage / depth / currency / source
  criticality: string           # critical / important / nice-to-have
  description: string           # What's missing
  recommendation: string        # What to do about it
coverage_score: float           # 0.0 to 1.0
should_continue: bool           # Whether to do more research
```

## Gap Types

### Coverage Gap
**Definition:** A research question has NO evidence at all.
**Criticality:** Critical
**Action:** Must return to research loop with this question.

### Depth Gap
**Definition:** Evidence exists but is shallow or incomplete.
**Criticality:** Important
**Action:** Reformulate question for deeper investigation.

### Currency Gap
**Definition:** Evidence may be outdated (version-specific, old dates).
**Criticality:** Important
**Action:** Seek more recent sources.

### Source Gap
**Definition:** Critical claim has only one source (no corroboration).
**Criticality:** Nice-to-have (balanced), Important (deep)
**Action:** Find additional sources to verify.

## Criticality Assessment

| Factor | Critical | Important | Nice-to-Have |
|--------|----------|-----------|--------------|
| Central to user's question? | Yes | Partially | No |
| Affects recommendations? | Yes | Possibly | No |
| Safety/security related? | Yes | Possibly | No |
| User explicitly asked? | Yes | Implicitly | No |

## Coverage Score

```
coverage_score = (
  questions_with_evidence / total_questions * 0.4 +
  average_evidence_depth * 0.3 +
  source_diversity_score * 0.2 +
  currency_score * 0.1
)
```

Thresholds by mode:
- **balanced:** Continue if coverage_score < 0.7
- **deep:** Continue if coverage_score < 0.85
- **autonomous:** Continue if coverage_score < 0.95 (or confidence threshold)

## Escalation Rules

1. If critical gaps found in balanced mode → recommend escalating to deep mode
2. If gaps persist after 2 additional research loops → mark as open question
3. If coverage_score doesn't improve after iteration → stop and note limitations

## Quality Checks

- [ ] All research questions mapped to evidence
- [ ] Gap types correctly classified
- [ ] Criticality assessment is reasonable
- [ ] Coverage score calculated correctly
- [ ] Escalation rules applied when appropriate
- [ ] Recommendations are actionable

## Failure Conditions

- Coverage analysis shows < 50% of questions have evidence
- Critical gaps cannot be filled after additional research
- All evidence is tier-3 only

## Success Conditions

- All critical questions have at least tier-2 evidence
- Coverage score meets mode threshold
- Gaps are identified and classified
- Recommendations are provided for each gap
