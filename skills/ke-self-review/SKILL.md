---
name: ke-self-review
description: "Use as the final quality gate before output is delivered. Runs a comprehensive checklist to verify research completeness, evidence quality, claim support, and output contract compliance. Last defense against low-quality output."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [quality, review, validation, gate, knowledge-engine]
    related_skills: [knowledge-engine, ke-synthesizer, ke-evidence-validator]
---

# Knowledge Engine — Self Review

The final quality gate. Runs a comprehensive checklist on the synthesized output before it reaches the user. Catches issues that slipped through earlier stages.

## When to Use

- After synthesis produces a draft analysis
- Before any output is delivered to the user
- In balanced, deep, and autonomous modes
- When the orchestrator needs a quality check

**Don't use for:**
- fast mode (self review is skipped)
- Evidence gathering (that's earlier stages)

## Core Principle

**Better to delay output than deliver bad output.** If the review fails, the orchestrator loops back to fix the issue — not deliver with known problems.

## Workflow

### Input

```
draft_output: object            # From synthesizer
research_questions: list        # Original questions
evidence_artifacts: list        # All collected evidence
mode: string                    # Current mode
contradictions: list            # Found contradictions
```

### Process

1. **Provider Check** — Was the right provider(s) selected?
2. **Coverage Check** — Are all research questions addressed?
3. **Follow-up Check** — Was additional research completed when needed?
4. **Gap Check** — Are gaps identified and marked?
5. **Contradiction Check** — Are contradictions addressed?
6. **Claim Support Check** — Does every claim have evidence?
7. **Recommendation Check** — Are recommendations actionable?
8. **Contract Check** — Does output follow the contract?
9. **Decision** — Pass, Revise, or Fail

### Output

```
review_status: string        # pass / revise / fail
checklist_results: object    # Results of each check
issues: list                 # Specific issues found
revision_instructions: string # What to fix (if revise)
```

## Review Checklist

### 1. Provider Selection ✓
- [ ] Correct provider(s) were used for the domain
- [ ] User preferences were respected
- [ ] Provider availability was verified
- [ ] Fallback providers were used if needed

### 2. Research Coverage ✓
- [ ] All research questions have at least one piece of evidence
- [ ] No question was skipped without explanation
- [ ] Evidence depth matches the mode requirements
- [ ] Follow-up questions were asked when initial evidence was insufficient

### 3. Gap Management ✓
- [ ] Gaps are explicitly identified (not hidden)
- [ ] Critical gaps triggered additional research
- [ ] Remaining gaps are documented with recommendations
- [ ] Coverage score meets mode threshold

### 4. Contradiction Handling ✓
- [ ] All contradictions were detected
- [ ] Resolvable contradictions were resolved with rationale
- [ ] Unresolvable contradictions are presented with both perspectives
- [ ] No contradictions were silently ignored

### 5. Claim Support ✓
- [ ] Every claim in the output has linked evidence
- [ ] No fabricated information (APIs, docs, citations)
- [ ] Confidence tiers are correctly assigned
- [ ] Facts and inferences are clearly separated

### 6. Recommendation Quality ✓
- [ ] Recommendations are specific (not vague)
- [ ] Recommendations are actionable (user can DO something)
- [ ] Recommendations include rationale
- [ ] Recommendations are prioritized

### 7. Output Contract Compliance ✓
- [ ] All required sections for the mode are present
- [ ] Executive Summary is standalone-readable
- [ ] Key Findings are evidence-backed
- [ ] Evidence section includes sources
- [ ] Risks section is honest about limitations
- [ ] Open Questions are specific

## Decision Logic

### PASS
All checklist items checked. No issues found. Output is ready for delivery.

### REVISE
Minor issues found that can be fixed:
- Missing evidence for one claim → go back to research loop for that specific claim
- Vague recommendation → reformulate with specificity
- Missing section → add the section
- Uncited claim → find evidence or remove claim

### FAIL
Critical issues found that require significant rework:
- Multiple claims without evidence
- Fabrication detected
- Major research questions unanswered
- Output doesn't follow contract at all

## Revision Instructions

When status is "revise", provide specific instructions:
```
issue: "Claim 'X supports Y' has no evidence"
instruction: "Return to research loop. Query provider about X's support for Y. If no evidence found, remove the claim."

issue: "Recommendation 'Consider using Z' is vague"
instruction: "Reformulate as 'Use Z because [reason]. Steps: 1. [specific step], 2. [specific step]'"
```

## Quality Checks

- [ ] All checklist items executed
- [ ] Decision logic applied correctly
- [ ] Issues are specific (not vague "needs improvement")
- [ ] Revision instructions are actionable
- [ ] Review doesn't pass output with known issues

## Failure Conditions

- Review passes output with fabricated claims
- Review fails output that's actually good (false negative)
- Revision instructions are too vague to act on

## Success Conditions

- Every checklist item is explicitly checked
- Issues are specific and actionable
- Decision accurately reflects output quality
- Revision instructions enable targeted fixes
