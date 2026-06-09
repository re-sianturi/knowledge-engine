---
name: ke-contradiction-checker
description: "Use when checking for contradictions between evidence sources. Detects direct conflicts, nuanced disagreements, temporal changes, and contextual differences. Resolves or flags contradictions for knowledge-engine synthesis."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [contradictions, cross-reference, validation, knowledge-engine]
    related_skills: [knowledge-engine, ke-evidence-validator, ke-synthesizer]
---

# Knowledge Engine — Contradiction Checker

Detects and resolves contradictions between evidence sources. Ensures the synthesizer has a coherent evidence base to work with, or knows where conflicts exist.

## When to Use

- After evidence validation completes
- In deep and autonomous modes
- Before synthesis begins
- When multiple sources provide conflicting information

**Don't use for:**
- fast or balanced modes (contradiction check is skipped)
- Topics with only one source

## Core Principle

**Disagreement between sources is information, not noise.** When sources contradict, the contradiction itself is a finding that the user needs to know about.

## Workflow

### Input

```
validated_evidence: list    # Evidence that passed validation
```

### Process

1. **Group by Topic** — Cluster evidence by the claim/topic it addresses
2. **Compare Within Groups** — Look for conflicting claims
3. **Classify Contradictions** — What type of conflict is it?
4. **Attempt Resolution** — Can the contradiction be resolved by source quality?
5. **Document** — Record all contradictions found and resolution status

### Output

```
contradictions: list        # All contradictions found
each contradiction:
  topic: string             # What the disagreement is about
  type: string              # direct / nuanced / temporal / contextual
  source_a: object          # First conflicting evidence
  source_b: object          # Second conflicting evidence
  resolution: string        # resolved / unresolvable / needs_context
  resolution_rationale: string  # Why this resolution was chosen
coherent_evidence: list     # Evidence with contradictions resolved
unresolvable: list          # Contradictions that must be flagged to user
```

## Contradiction Types

### Direct Contradiction
**Definition:** Source A says X, Source B says not-X.
**Example:** "Function returns a Promise" vs "Function returns void"
**Resolution:** Prefer higher-confidence source. If same tier, prefer more recent.

### Nuanced Contradiction
**Definition:** Sources agree on facts but disagree on implications or recommendations.
**Example:** "Use REST for simplicity" vs "Use REST only for simple APIs"
**Resolution:** Both perspectives are valid. Include both in synthesis.

### Temporal Contradiction
**Definition:** Older source says X, newer source says Y. Likely version change.
**Example:** v2 docs say "required parameter" but v3 docs say "optional"
**Resolution:** Prefer newer source. Note the version change.

### Contextual Contradiction
**Definition:** Both claims are true but in different contexts.
**Example:** "SQLite is fine for production" (small scale) vs "Don't use SQLite in production" (high scale)
**Resolution:** Preserve both with their contexts.

## Resolution Strategy

### Priority Order for Resolution

1. **Source Confidence** — tier_1 > tier_2 > tier_3
2. **Recency** — newer > older
3. **Specificity** — specific > general
4. **Official** — official docs > community > individual

### When Resolution Fails

If contradiction cannot be resolved:
1. Document both perspectives
2. Note the confidence level of each
3. Include in output as "Open Question"
4. Let the user decide which to trust

## Quality Checks

- [ ] All evidence grouped by topic
- [ ] Within-group comparison completed
- [ ] Contradiction types correctly classified
- [ ] Resolution attempted for all contradictions
- [ ] Unresolvable contradictions documented with both perspectives
- [ ] Coherent evidence list is actually coherent

## Failure Conditions

- Critical contradiction found in tier_1 sources that can't be resolved
- More than 30% of evidence is contradictory
- Resolution logic is inconsistent

## Success Conditions

- All contradictions identified and classified
- Resolvable contradictions are resolved with rationale
- Unresolvable contradictions are documented for user
- Coherent evidence list is ready for synthesis
