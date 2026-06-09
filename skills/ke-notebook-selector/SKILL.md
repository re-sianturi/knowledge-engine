---
name: ke-notebook-selector
description: "Use when selecting which knowledge provider to query. Matches research questions to the best provider based on domain, availability, and topic coverage. Part of the knowledge-engine orchestrator."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [provider-selection, routing, knowledge-engine]
    related_skills: [knowledge-engine, ke-notebooklm, ke-github-docs, ke-local-markdown, ke-pdf-library]
---

# Knowledge Engine — Notebook Selector

Selects the appropriate knowledge provider(s) for each research question. Routes queries to the best available source based on domain matching, provider capabilities, and availability.

## When to Use

- After planning produces research questions
- Before executing any research loop
- When the user specifies or implies a particular source

**Don't use for:**
- Questions that don't need knowledge providers (pure reasoning)

## Provider Registry

### Available Providers

| Provider | Best For | Availability Check | Skill Path |
|----------|----------|-------------------|------------|
| **NotebookLM** | User-uploaded documents, domain-specific knowledge | Auth status + notebook library | `providers/ke-notebooklm/SKILL.md` |
| **GitHub Docs** | Open-source documentation, API references, code examples | Repository URL provided | `providers/ke-github-docs/SKILL.md` |
| **Local Markdown** | Project docs, internal knowledge base, Obsidian vault | File system scan | `providers/ke-local-markdown/SKILL.md` |
| **PDF Library** | Research papers, technical specifications, manuals | PDF file paths | `providers/ke-pdf-library/SKILL.md` |
| **Web Search** | General knowledge, current information, broad topics | Always available (fallback) | Built-in `web_search` tool |

### Domain → Provider Mapping

| Domain | Primary Provider | Secondary Provider |
|--------|-----------------|-------------------|
| Coding / API | GitHub Docs | Web Search |
| Project-specific | Local Markdown | NotebookLM |
| Research Papers | PDF Library | Web Search |
| Business / Strategy | NotebookLM | Web Search |
| Marketing / SEO | NotebookLM | Web Search |
| General Knowledge | Web Search | NotebookLM |
| Documentation | GitHub Docs | Local Markdown |
| Technical Specs | PDF Library | GitHub Docs |

## Workflow

### Input

```
research_questions: list    # From planner
domain: string              # Detected domain
user_preferences: object    # Any user-specified sources
```

### Process

1. **Check user preferences** — Did the user specify a source? Use it.
2. **Check provider availability** — Is the provider accessible?
   - NotebookLM: Check auth status and notebook library
   - GitHub Docs: Check if repo URL is provided
   - Local Markdown: Check if docs directory exists
   - PDF Library: Check if PDF files are available
3. **Match domain to provider** — Use domain mapping table
4. **Select primary + secondary** — Use primary if available, secondary as backup
5. **If no provider matches** — Fall back to web_search

### Output

```
selected_providers: list    # Ordered list of providers to use
provider_rationale: dict    # Why each provider was selected
fallback: string            # Fallback provider if primary fails
```

## Selection Rules

### Rule 1: User Preference Wins

If the user says "check my NotebookLM" or "look at the GitHub repo" — use that provider regardless of domain mapping.

### Rule 2: Availability Over Preference

If the preferred provider is unavailable (no auth, no files), use the next best option and inform the user.

### Rule 3: Multiple Providers for Deep Mode

In deep and autonomous modes, always consider using multiple providers for cross-validation:
- Primary provider for main evidence
- Secondary provider for validation
- Web search for current information

### Rule 4: Provider Stays Consistent Per Topic

Within a single research session, keep the provider consistent for related questions. Don't switch providers mid-topic unless the first one fails.

### Rule 5: Graceful Degradation

If a provider fails mid-research:
1. Log the failure
2. Switch to secondary provider
3. Continue research without interruption
4. Note the provider switch in the evidence metadata

## Quality Checks

- [ ] User preferences checked first
- [ ] Provider availability verified before selection
- [ ] Domain mapping applied correctly
- [ ] Fallback provider identified
- [ ] Multiple providers used for deep/autonomous modes
- [ ] Provider rationale documented

## Failure Conditions

- No providers available for the domain
- All providers fail availability checks
- User-specified provider unavailable with no fallback

## Success Conditions

- At least one provider selected and available
- Selection rationale is clear
- Fallback provider is identified
- Domain mapping is correctly applied
