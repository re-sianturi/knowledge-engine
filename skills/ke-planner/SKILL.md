---
name: ke-planner
description: "Use when decomposing a user query into structured research questions. Converts broad questions into specific, answerable research sub-questions with priority ordering and scope definition."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [planning, decomposition, research, questions]
    related_skills: [knowledge-engine, ke-research-loop]
---

# Knowledge Engine — Planner

Decomposes user intent into structured, ordered research questions. The planner is the bridge between "what the user asked" and "what we need to research."

## When to Use

- After intent detection confirms research is needed
- Before any research loop begins
- When a user query is too broad for a single question

**Don't use for:**
- Simple factual lookups that don't need decomposition
- Follow-up questions that refine existing research

## Workflow

### Input

```
user_query: string          # Original user question
domain: string              # Detected domain (coding, business, etc.)
mode: string                # fast / balanced / deep / autonomous
constraints: list           # Any explicit constraints from user
```

### Process

1. **Parse the query** — identify the core topic, sub-topics, and implicit questions
2. **Identify domain** — which knowledge areas does this touch?
3. **Decompose** — break into specific, answerable sub-questions
4. **Prioritize** — order by dependency and importance
5. **Define scope** — what's in scope and what's explicitly out
6. **Set success criteria** — how do we know research is complete?

### Output

```
research_questions: list    # Ordered list of specific questions
scope: object               # What's in/out of scope
success_criteria: list      # How to know when research is complete
domain: string              # Confirmed domain
estimated_complexity: string # low / medium / high / critical
```

## Decomposition Rules

### Rule 1: Never Accept a Single Broad Question

Input: "How does authentication work?"
Output:
1. What authentication mechanisms are available?
2. How does token-based auth work?
3. How does session-based auth work?
4. What are the security implications of each?
5. What are the implementation patterns?
6. What are common mistakes?
7. How do you migrate between auth strategies?

### Rule 2: Cover the Full Aspect Spectrum

For any technical topic, decompose into:
- **Definition** — What is it?
- **Architecture** — How is it structured?
- **Mechanism** — How does it work?
- **Implementation** — How do I use it?
- **Security** — What are the risks?
- **Performance** — What are the trade-offs?
- **Migration** — How do I adopt it?
- **Edge Cases** — What breaks?
- **Best Practices** — What do experts recommend?
- **Anti-patterns** — What should I avoid?

### Rule 3: Respect Mode Limits

| Mode | Max Questions | Depth |
|------|--------------|-------|
| fast | 3 | Surface-level |
| balanced | 6 | Standard depth |
| deep | 10 | Full aspect coverage |
| autonomous | 15+ | Exhaustive |

### Rule 4: Order by Dependency

Questions that other questions depend on come first.
Example: "What is OAuth?" must come before "How do I implement OAuth?"

### Rule 5: Include Success Criteria

For each set of research questions, define what "done" looks like:
- All questions have at least one piece of evidence
- Key trade-offs are identified
- Recommendations are actionable

## Priority Ordering

1. **Foundation questions** — Must be answered first (definitions, prerequisites)
2. **Core mechanism questions** — How the thing actually works
3. **Implementation questions** — How to use it
4. **Trade-off questions** — Pros, cons, alternatives
5. **Edge case questions** — What can go wrong
6. **Best practice questions** — Expert recommendations

## Quality Checks

- [ ] Every question is specific and answerable
- [ ] No question is too broad ("How does X work?" is too broad)
- [ ] Questions are ordered by dependency
- [ ] Success criteria are measurable
- [ ] Mode limits are respected
- [ ] Scope boundaries are clear

## Failure Conditions

- Producing fewer than 2 questions for any non-trivial query
- Questions that are too broad to answer with evidence
- Missing dependency ordering
- No success criteria defined

## Success Conditions

- All questions are specific and answerable
- Questions cover the full aspect spectrum for the domain
- Ordering respects dependencies
- Success criteria are clear and measurable
- Scope is well-defined with explicit boundaries
