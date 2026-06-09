---
name: ke-github-docs
description: "Use when querying GitHub repository documentation for source-grounded answers. Extracts README, wiki, code comments, API docs, and examples from repositories. Provider for knowledge-engine research."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [github, documentation, code, provider, knowledge-engine]
    related_skills: [knowledge-engine, ke-notebook-selector]
---

# Knowledge Engine — GitHub Docs Provider

Extracts and queries documentation from GitHub repositories. Covers README files, wiki pages, code comments, API documentation, and code examples.

## When to Use

- User references a specific GitHub repository
- Query about open-source library/framework documentation
- API reference questions for GitHub-hosted projects
- Code examples from real repositories

**Don't use for:**
- Private repositories (unless gh CLI is authenticated)
- Questions not related to a specific repository
- Real-time data (repo state is point-in-time)

## Architecture

```
GitHub Docs Provider
├── Repository Resolver   # Clone/fetch repository
├── Doc Extractor         # Parse README, wiki, docs/
├── Code Analyzer         # Extract comments, docstrings
├── API Doc Parser        # Parse OpenAPI/Swagger specs
└── Query Engine          # Search extracted content
```

## Prerequisites

1. `gh` CLI authenticated (for private repos) or public repo URL
2. `git` installed
3. Python 3.8+

## Repository Resolution

### By URL

```bash
# Full URL
python3 query_github.py --repo "https://github.com/facebook/react"

# Shorthand
python3 query_github.py --repo "facebook/react"
```

### By Search

```bash
python3 query_github.py --search "react hooks documentation" --limit 5
```

## Documentation Extraction

### Sources Extracted

| Source | Location | Priority |
|--------|----------|----------|
| README | `/README.md` | High |
| Docs | `/docs/`, `/doc/` | High |
| API Spec | `/openapi.yaml`, `/swagger.json` | High |
| Wiki | GitHub Wiki pages | Medium |
| Code Comments | Inline comments, docstrings | Medium |
| Examples | `/examples/`, `/sample/` | Medium |
| Changelog | `/CHANGELOG.md` | Low |
| Contributing | `/CONTRIBUTING.md` | Low |

### Extraction Process

1. Clone/fetch repository (shallow clone for speed)
2. Scan for documentation files
3. Parse markdown, RST, and code comments
4. Build searchable index
5. Cache for subsequent queries

## Querying

### Basic Query

```bash
python3 query_github.py --repo "facebook/react" \
  --question "How does useEffect work?"
```

### Query with Scope

```bash
python3 query_github.py --repo "facebook/react" \
  --question "How does useEffect work?" \
  --scope "docs, api" \
  --branch "main"
```

### Response Format

```json
{
  "answer": "useEffect is a Hook that lets you synchronize...",
  "sources": [
    {
      "file": "docs/hooks-effect.md",
      "excerpt": "useEffect is a Hook that lets you synchronize...",
      "url": "https://github.com/facebook/react/blob/main/docs/hooks-effect.md"
    }
  ],
  "repository": "facebook/react",
  "branch": "main"
}
```

## Code Analysis

### Comment Extraction

The provider extracts:
- Python docstrings
- JSDoc comments
- Javadoc comments
- Inline comments (#, //)
- Type annotations and hints

### API Detection

Automatically detects API documentation from:
- OpenAPI/Swagger spec files
- Route definitions (Express, Flask, FastAPI)
- GraphQL schema files
- Protocol Buffer definitions

## Caching

- Repository clones cached in `data/repos/`
- Extracted docs cached with TTL (24 hours)
- Cache invalidation on new commits (if monitoring enabled)

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `repo_not_found` | Invalid URL/name | Verify repository exists |
| `auth_required` | Private repo, no auth | Run `gh auth login` |
| `clone_failed` | Network issue | Retry with backoff |
| `no_docs` | Repository has no docs | Report to orchestrator |
| `branch_not_found` | Invalid branch | Fall back to default branch |

## Quality Checks

- [ ] Repository exists and is accessible
- [ ] Documentation files were found
- [ ] Query returned relevant results
- [ ] Sources include file paths and URLs
- [ ] Code comments extracted where relevant

## Failure Conditions

- Repository doesn't exist or is inaccessible
- No documentation files found in repository
- Clone fails after retries
- Query returns no relevant results

## Success Conditions

- Repository resolved successfully
- Documentation extracted from multiple sources
- Query returns answer with file-level citations
- Response follows provider output interface
