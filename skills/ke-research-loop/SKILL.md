---
name: ke-research-loop
description: "Use when executing decomposed research questions against knowledge providers. Manages the iterative questioning process, captures evidence, and ensures comprehensive coverage. Core engine of knowledge-engine."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, questioning, evidence, iteration, knowledge-engine]
    related_skills: [knowledge-engine, ke-planner, ke-notebook-selector, ke-evidence-validator]
---

# Knowledge Engine — Research Loop

The core research engine. Executes decomposed questions against knowledge providers, captures evidence with source attribution, and iterates until sufficient coverage is achieved.

## When to Use

- After planning produces decomposed research questions
- After provider selection identifies which source(s) to query
- As the primary evidence-gathering mechanism

**Don't use for:**
- Questions that don't need evidence
- Tasks that are purely reasoning-based

## Core Principle

**Never ask one question.** Every topic decomposes into multiple aspects. The research loop ensures each aspect gets its own targeted question with evidence capture.

## Workflow

### Input

```
research_questions: list        # From planner
selected_providers: list        # From notebook-selector
mode: string                    # fast / balanced / deep / autonomous
max_iterations: int             # From execution-modes.yaml
```

### Process

For each research question:

1. **Formulate** — Convert the research question into a provider-specific query
2. **Execute** — Send the query to the selected provider
3. **Capture** — Record the response as an evidence artifact
4. **Tag** — Add source, confidence tier, timestamp
5. **Evaluate** — Is the evidence sufficient? If not, reformulate and re-query
6. **Move on** — When sufficient, proceed to next question

### Output

```
evidence_artifacts: list    # All captured evidence
each artifact:
  question_id: string       # Which research question this answers
  content: string           # The evidence text
  source: string            # Provider name + specific source
  source_url: string        # URL or path if available
  confidence: string        # tier_1, tier_2, tier_3
  timestamp: string         # When retrieved
  query_used: string        # The actual query sent to provider
  metadata: dict            # Provider-specific metadata
```

## Query Formulation Rules

### Rule 1: One Aspect Per Question

Bad: "Tell me about authentication"
Good: "What token storage mechanisms does the auth library support?"

### Rule 2: Be Specific

Bad: "How does caching work?"
Good: "What is the default TTL for Redis cache entries in this framework?"

### Rule 3: Ask for Evidence, Not Opinions

Bad: "Is GraphQL better than REST?"
Good: "What are the documented performance characteristics of GraphQL vs REST for read-heavy workloads?"

### Rule 4: Include Context

When querying providers, include relevant context:
- The framework/library being discussed
- The version if relevant
- The use case or constraint

### Rule 5: Reformulate on Insufficient Response

If the provider returns vague or incomplete evidence:
1. Make the question more specific
2. Break it into sub-questions
3. Try a different angle
4. If still insufficient after 3 attempts, mark as gap

## Evidence Capture Rules

### Required Metadata

Every evidence artifact MUST include:
- `question_id` — Links evidence to the research question
- `source` — Where the evidence came from
- `confidence` — Quality tier (tier_1, tier_2, tier_3)
- `timestamp` — When the evidence was captured

### Confidence Assignment

| Source Type | Confidence |
|-------------|-----------|
| Official documentation | tier_1 |
| Source code | tier_1 |
| API specification | tier_1 |
| Community docs (maintained) | tier_2 |
| Expert blog post | tier_2 |
| Stack Overflow (high votes) | tier_2 |
| Single blog post | tier_3 |
| Forum comment | tier_3 |
| Unverified claim | tier_3 |

### Deduplication

If multiple sources provide the same evidence:
1. Keep the highest-confidence version
2. Note that corroboration exists
3. Don't duplicate in output

## Iteration Control

| Mode | Max Iterations Per Question | Reformulation Attempts |
|------|---------------------------|----------------------|
| fast | 1 | 1 |
| balanced | 2 | 2 |
| deep | 3 | 3 |
| autonomous | unlimited | 5 |

## Quality Checks

- [ ] Every research question has at least one evidence artifact
- [ ] All artifacts have required metadata
- [ ] Confidence tiers are correctly assigned
- [ ] No fabricated evidence included
- [ ] Deduplication applied
- [ ] Insufficient responses trigger reformulation

## Failure Conditions

- Provider returns no useful evidence after max reformulation attempts
- All providers fail for a question
- Evidence is contradictory without resolution path

## Success Conditions

- Every research question has at least one piece of evidence
- Evidence has proper source attribution
- Confidence tiers are assigned
- Coverage is sufficient for the selected mode
