---
name: knowledge-engine
description: "Use when you need source-grounded research, deep investigation, evidence-based analysis, or comprehensive knowledge synthesis. Universal research and knowledge layer that decomposes questions, gathers evidence from multiple providers (NotebookLM, GitHub, local docs, PDFs), validates claims, detects contradictions, and produces structured actionable output. Works for coding, API research, documentation, marketing, SEO, product, business, career, learning, strategy, and deep research."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, knowledge, notebooklm, evidence, analysis, deep-research, providers]
    related_skills:
      - web-research
      - arxiv
      - youtube-content
      - ocr-and-documents
      - notion
---

# Knowledge Engine

Universal research and knowledge layer for Hermes agents. Orchestrates source-grounded research by decomposing questions, gathering evidence from pluggable knowledge providers, validating claims, detecting contradictions, and producing structured actionable output.

**Core Philosophy:** Knowledge and reasoning are SEPARATE. Knowledge providers (NotebookLM, GitHub, PDFs, local docs) supply evidence. Hermes reasons over that evidence. Never mix them.

## When to Use

- User asks a research question that needs evidence-backed answers
- User says "research this", "investigate", "deep dive", "analyze"
- User wants source-grounded answers (not hallucinated)
- User has documents/knowledge bases to query against
- Any domain: coding, API, business, marketing, strategy, learning
- User wants structured output with evidence, recommendations, and action plans

**Don't use for:**
- Simple factual lookups (use web_search directly)
- Tasks that don't need evidence (creative writing, brainstorming)
- Real-time data queries (use appropriate tools directly)

## Architecture Overview

```
User Query
    ↓
[Intent Detection] ← What does the user actually need?
    ↓
[Mode Selection] ← fast / balanced / deep / autonomous
    ↓
[Planner] ← Decompose into research questions
    ↓
[Provider Selector] ← Which knowledge source(s)?
    ↓
[Research Loop] ← Ask decomposed questions, gather evidence
    ↓
[Gap Detector] ← What's still missing? (balanced+)
    ↓
[Additional Research] ← Fill gaps with more queries
    ↓
[Evidence Validator] ← Is this evidence trustworthy?
    ↓
[Contradiction Checker] ← Do sources disagree? (deep+)
    ↓
[Synthesizer] ← Combine evidence into coherent analysis
    ↓
[Self Review] ← Final quality gate
    ↓
[Structured Output] ← Output contract compliance
```

## Execution Modes

Defined in `config/execution-modes.yaml`. The orchestrator selects mode based on:

| Mode | Loops | Gap Detection | Contradiction Check | Self Review | Use When |
|------|-------|---------------|--------------------| ------------|----------|
| **fast** | 1 | ✗ | ✗ | ✗ | Simple factual questions |
| **balanced** | 2 | ✓ | ✗ | ✓ | Standard research (default) |
| **deep** | 3 | ✓ | ✓ | ✓ | Complex analysis, strategic decisions |
| **autonomous** | unlimited | ✓ | ✓ | ✓ | "Keep going until confident" |

**Mode override:** User can specify `--mode fast`, `--mode deep`, or `--mode autonomous` in their request.

## Orchestration Rules

1. **Only the orchestrator controls execution flow.** No sub-skill invokes itself or others directly.
2. **Every research iteration produces evidence artifacts** — never empty-handed loops.
3. **Mode can escalate** — if gap detector finds critical gaps in balanced mode, orchestrator may escalate to deep mode.
4. **Provider selection is dynamic** — based on topic domain, not hardcoded.
5. **Evidence always precedes reasoning** — research loop completes before synthesis begins.
6. **Self review is the final gate** — output that fails review gets re-processed.

## Workflow (Step by Step)

### Step 1: Intent Detection

Analyze the user's request to determine:
- **Topic domain:** coding, API, business, marketing, strategy, etc.
- **Research depth needed:** quick lookup vs deep investigation
- **Explicit constraints:** specific sources, time limits, format requirements
- **Implicit expectations:** does the user expect evidence? citations? action plans?

Parse mode hints from the request:
- "quick", "brief", "what is" → fast
- "explain", "how to", "compare" → balanced
- "deep dive", "thorough", "comprehensive" → deep
- "everything", "exhaustive", "keep going" → autonomous

### Step 2: Planning

Load `skills/ke-planner/SKILL.md` and execute planning phase.

**Input:** User query, detected domain, selected mode.
**Output:** Ordered list of research questions, scope definition, success criteria.

The planner decomposes the user's question into specific, answerable research sub-questions. Never accept a single broad question — always decompose.

### Step 3: Provider Selection

Load `skills/ke-notebook-selector/SKILL.md` and select knowledge provider(s).

**Input:** Research questions, domain, available providers.
**Output:** Selected provider(s) with rationale.

Provider selection logic:
1. Check if user specified a provider → use it
2. Match domain to provider capabilities
3. Check provider availability (auth status, file existence)
4. If multiple providers match, use all of them
5. If no provider matches, fall back to web_search

### Step 4: Research Loop

Load `skills/ke-research-loop/SKILL.md` and execute research.

**Input:** Research questions, selected provider(s).
**Output:** Raw evidence artifacts with source attribution.

For each research question:
1. Formulate the question for the provider
2. Execute the query
3. Capture the response as evidence
4. Tag with source, confidence tier, and timestamp
5. If response is insufficient, reformulate and re-query

**Critical rule:** Never ask one question per topic. Decompose into aspects:
- Overview / What is it?
- Architecture / How does it work?
- Implementation / How do I use it?
- Security / What are the risks?
- Migration / How do I get there?
- Edge cases / What breaks?
- Best practices / What do experts recommend?
- Examples / Show me working code
- Common mistakes / What should I avoid?

### Step 5: Gap Detection (balanced+)

Load `skills/ke-gap-detector/SKILL.md` and analyze coverage.

**Input:** Research questions, gathered evidence.
**Output:** Gap report — what's missing, how critical, recommended actions.

Gap types:
- **Coverage gap:** A research question has no evidence
- **Depth gap:** Evidence exists but is shallow
- **Currency gap:** Evidence may be outdated
- **Source gap:** Only one source for a critical claim

If critical gaps found → return to Step 4 with additional questions.

### Step 6: Evidence Validation

Load `skills/ke-evidence-validator/SKILL.md` and validate all evidence.

**Input:** Raw evidence artifacts.
**Output:** Validated evidence with confidence scores.

Validation checks:
- Source exists and is accessible
- Claim is actually supported by the cited excerpt
- Evidence is current (not outdated)
- No fabrication detected (API exists, function is real, etc.)
- Confidence tier assigned per evidence-policy.yaml

### Step 7: Contradiction Detection (deep+)

Load `skills/ke-contradiction-checker/SKILL.md` and check for conflicts.

**Input:** Validated evidence from multiple sources.
**Output:** Contradiction report with resolution recommendations.

Contradiction types:
- **Direct:** Source A says X, Source B says not-X
- **Nuanced:** Sources agree on facts but disagree on implications
- **Temporal:** Older source says X, newer source says Y (version changes)
- **Contextual:** Both true but in different contexts

Resolution strategy:
1. Prefer primary sources over secondary
2. Prefer recent over outdated
3. Prefer official over community
4. If unresolvable → flag as open question in output

### Step 8: Synthesis

Load `skills/ke-synthesizer/SKILL.md` and produce analysis.

**Input:** Validated evidence, contradiction report, original research questions.
**Output:** Draft analysis following output contract structure.

Synthesis rules:
- Every claim must reference evidence
- Use citation format from evidence-policy.yaml
- Preserve uncertainty markers
- Separate facts from inferences
- Include confidence indicators

### Step 9: Self Review

Load `skills/ke-self-review/SKILL.md` and run quality gate.

**Input:** Draft analysis.
**Output:** Approved analysis OR revision instructions.

Review checklist:
- [ ] Correct provider(s) selected
- [ ] All research questions addressed
- [ ] Follow-up research completed
- [ ] Gaps identified and marked
- [ ] Contradictions checked and resolved/flagged
- [ ] No unsupported claims
- [ ] Recommendations are actionable
- [ ] Output contract compliance verified

If any check fails → return to the relevant step for correction.

### Step 10: Output Generation

Format the approved analysis according to the output contract defined in `config/output-contract.yaml`.

Sections required for each mode:
- **fast:** Executive Summary, Key Findings, Evidence, Recommendations
- **balanced:** + Detailed Analysis, Risks, Open Questions
- **deep:** + Implementation Notes, Next Research, Action Plan
- **autonomous:** All sections

## Provider Interface

The orchestrator communicates with knowledge providers through a common interface:

```
Provider Input:
  - question: string          # The research question
  - context: string           # Additional context for the question
  - max_results: int          # Maximum results to return

Provider Output:
  - evidence: list            # List of evidence artifacts
  - each artifact:
    - content: string         # The actual evidence text
    - source: string          # Where it came from
    - confidence: string      # tier_1, tier_2, tier_3
    - timestamp: string       # When it was retrieved
    - metadata: dict          # Provider-specific metadata
```

Available providers:
- **NotebookLM** → `providers/ke-notebooklm/SKILL.md` — Browser-automated NotebookLM queries
- **GitHub Docs** → `providers/ke-github-docs/SKILL.md` — Repository documentation
- **Local Markdown** → `providers/ke-local-markdown/SKILL.md` — Local file system docs
- **PDF Library** → `providers/ke-pdf-library/SKILL.md` — PDF document extraction

**Adding new providers:** Create a new SKILL.md in `providers/` following the interface contract above. Register it in the notebook-selector's provider registry.

## Evidence Policy

Defined in `config/evidence-policy.yaml`. Key rules:

1. **Evidence before reasoning** — research completes before analysis begins
2. **No fabrication** — every claim traces to a source
3. **Source transparency** — every evidence includes source identifier
4. **Explicit gaps** — unavailable evidence reported, not hidden

Evidence quality tiers:
- **Tier 1 (Primary):** Official docs, source code, specs — weight 1.0
- **Tier 2 (Secondary):** Community docs, expert blogs — weight 0.7
- **Tier 3 (Tertiary):** Single sources, unverified — weight 0.3
- **Tier 4 (Unacceptable):** Fabricated, unverifiable — EXCLUDED

## Output Contract

Defined in `config/output-contract.yaml`. Every response must produce:

1. **Executive Summary** — 2-4 sentence standalone overview
2. **Key Findings** — Bulleted discoveries (3-10 items)
3. **Evidence** — Source-grounded support for each finding
4. **Detailed Analysis** — WHY, not just WHAT. Mechanisms, trade-offs.
5. **Recommendations** — Actionable next steps with rationale
6. **Risks** — Limitations, caveats, failure modes
7. **Implementation Notes** — Practical step-by-step (deep+)
8. **Open Questions** — What remains unknown
9. **Next Research** — Follow-up directions
10. **Action Plan** — Prioritized concrete steps

## Common Pitfalls

1. **Asking one broad question instead of decomposing.** Always break "How does X work?" into 5-10 specific aspects.

2. **Reasoning before gathering evidence.** The research loop MUST complete before synthesis. If you catch yourself analyzing without evidence, stop and research first.

3. **Fabricating API endpoints or documentation.** If you can't find evidence that an API exists, say "Evidence unavailable" — don't invent it.

4. **Skipping gap detection in balanced mode.** Even if research seems complete, run the gap detector. It catches blind spots.

5. **Using fast mode for complex questions.** If the topic has nuance, trade-offs, or controversy, use deep mode. Fast mode will miss critical aspects.

6. **Not escalating mode when gaps are found.** If gap detector finds critical gaps in balanced mode, the orchestrator should escalate to deep mode automatically.

7. **Ignoring contradictions.** When sources disagree, don't pick one and hide the other. Flag the contradiction and explain both perspectives.

8. **Output without actionable recommendations.** Every response must end with "what should the user DO?" — not just "here's what I found."

9. **Treating all evidence equally.** A tier-1 official doc is more reliable than a tier-3 forum post. Weight accordingly in synthesis.

10. **Forgetting to mark open questions.** If research couldn't answer something, explicitly say so. Don't leave gaps that look like completeness.

## Verification Checklist

Before marking any knowledge-engine task complete:

- [ ] All research questions have evidence
- [ ] No claims without source attribution
- [ ] Confidence tiers assigned to all evidence
- [ ] Gaps explicitly marked (not hidden)
- [ ] Contradictions flagged or resolved
- [ ] Output follows contract for selected mode
- [ ] Recommendations are specific and actionable
- [ ] Self review passed all checks

## One-Shot Recipes

### Recipe 1: Quick API Lookup (fast mode)
```
User: "What does the fetch API's signal option do?"
→ Mode: fast
→ Provider: web_search (no local docs needed)
→ Single research question → evidence → output
```

### Recipe 2: Architecture Decision (balanced mode)
```
User: "Compare REST vs GraphQL for our e-commerce API"
→ Mode: balanced
→ Decompose: performance, flexibility, caching, tooling, learning curve
→ Provider: web_search + local markdown (if project docs exist)
→ 2 research loops → gap check → synthesis → output
```

### Recipe 3: Deep Technical Investigation (deep mode)
```
User: "Deep dive into our authentication system security"
→ Mode: deep
→ Decompose: token storage, session management, CSRF, XSS, OAuth flow, rate limiting
→ Provider: local markdown (codebase) + web_search (best practices)
→ 3 research loops → gap check → contradiction check → synthesis → review → output
```

### Recipe 4: Autonomous Research Mission (autonomous mode)
```
User: "Research everything about migrating from monolith to microservices. Keep going until you're confident."
→ Mode: autonomous
→ Decompose: architecture patterns, data migration, service mesh, observability, team structure, rollback strategy
→ Provider: all available
→ Unlimited loops → gap detection → contradiction check → confidence threshold check → synthesis → review → output
```
