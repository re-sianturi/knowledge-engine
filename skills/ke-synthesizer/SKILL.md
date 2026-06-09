---
name: ke-synthesizer
description: "Use when combining validated evidence into coherent analysis. Produces structured output following the knowledge-engine output contract. Transforms evidence artifacts into actionable insights with proper citations."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [synthesis, analysis, output, knowledge-engine]
    related_skills: [knowledge-engine, ke-evidence-validator, ke-contradiction-checker, ke-self-review]
---

# Knowledge Engine — Synthesizer

Transforms validated evidence into structured, actionable analysis. The synthesizer is where reasoning happens — but only over evidence that has been gathered and validated.

## When to Use

- After evidence validation completes
- After contradiction checking (deep+ modes)
- When ready to produce the final analysis
- After all research loops have completed

**Don't use for:**
- Gathering evidence (that's research-loop's job)
- Validating evidence (that's evidence-validator's job)
- Final quality checks (that's self-review's job)

## Core Principle

**Reason over evidence, not over assumptions.** Every claim in the synthesis must trace back to a specific piece of evidence. If there's no evidence, there's no claim.

## Workflow

### Input

```
validated_evidence: list        # From evidence-validator
contradictions: list            # From contradiction-checker
research_questions: list        # From planner
mode: string                    # Current execution mode
output_contract: object         # Required output sections
```

### Process

1. **Organize by Topic** — Group evidence by the questions it answers
2. **Identify Key Findings** — What are the most important discoveries?
3. **Build Evidence Chain** — Link each finding to its supporting evidence
4. **Analyze** — WHY does this matter? What are the implications?
5. **Synthesize Perspectives** — If contradictions exist, present both
6. **Generate Recommendations** — What should the user DO?
7. **Identify Risks** — What could go wrong?
8. **Format Output** — Follow output contract structure

### Output

Structured analysis following the output contract for the selected mode.

## Synthesis Rules

### Rule 1: Every Claim Needs Evidence

No claim appears in the output without a linked evidence artifact. Period.

### Rule 2: Separate Facts from Inferences

- **Fact:** "The API returns JSON by default" [Source: Official docs]
- **Inference:** "This suggests the framework prioritizes web clients" [Based on: API design pattern analysis]

Label inferences clearly. They're valuable but different from facts.

### Rule 3: Preserve Uncertainty

If evidence is weak or incomplete, say so:
- "Based on limited evidence..."
- "One source suggests... (unverified)"
- "The documentation is unclear on this point..."

### Rule 4: Use Citation Format

Follow the citation format from `config/evidence-policy.yaml`:
```
[Source: source_name](source_url)
Excerpt: "relevant excerpt"
Confidence: tier_1/tier_2/tier_3
```

### Rule 5: Address Contradictions

If contradictions were found:
- Present both perspectives
- Note which has stronger evidence
- If unresolvable, let the user decide
- Don't silently pick one side

### Rule 6: Recommendations Must Be Actionable

Bad: "Consider using a different approach"
Good: "Replace the synchronous call with async/await pattern. Example: [code]. This reduces latency by avoiding thread blocking."

### Rule 7: Include Confidence Indicators

For key findings, indicate evidence strength:
- ✅ Strong evidence (multiple tier-1 sources)
- ⚠️ Moderate evidence (tier-2 sources)
- ❓ Weak evidence (single tier-3 source)

## Output Structure by Mode

### Fast Mode
1. Executive Summary (2-4 sentences)
2. Key Findings (3-5 bullets)
3. Evidence (source-grounded support)
4. Recommendations (1-3 actions)

### Balanced Mode
All fast sections plus:
5. Detailed Analysis (mechanisms, trade-offs)
6. Risks (limitations, caveats)
7. Open Questions (what's still unknown)

### Deep Mode
All balanced sections plus:
8. Implementation Notes (step-by-step)
9. Next Research Opportunities
10. Action Plan (prioritized steps)

### Autonomous Mode
All deep sections with maximum depth in each.

## Quality Checks

- [ ] Every claim has linked evidence
- [ ] Facts and inferences are separated
- [ ] Uncertainty is preserved (not hidden)
- [ ] Citations follow the required format
- [ ] Contradictions are addressed (not ignored)
- [ ] Recommendations are specific and actionable
- [ ] Output follows contract for selected mode
- [ ] Confidence indicators are accurate

## Failure Conditions

- Claims appear without evidence
- Contradictions are silently resolved
- Recommendations are vague or unactionable
- Output doesn't follow the contract

## Success Conditions

- All claims trace to evidence
- Uncertainty is honestly represented
- Contradictions are addressed transparently
- Recommendations are specific and actionable
- Output structure matches the mode's contract
