---
name: ke-notebooklm
description: "Use when querying Google NotebookLM for source-grounded answers from uploaded documents. Browser-automated provider with persistent auth, notebook library management, and citation-first responses. Primary knowledge provider for knowledge-engine."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [notebooklm, browser, google, provider, knowledge-engine]
    related_skills: [knowledge-engine, ke-notebook-selector]
---

# Knowledge Engine — NotebookLM Provider

Browser-automated provider for Google NotebookLM. Queries uploaded documents for source-grounded answers with persistent authentication and notebook library management.

## When to Use

- User has uploaded documents to NotebookLM
- Domain-specific knowledge that's not publicly available
- When source-grounded answers are critical (reduced hallucination)
- User explicitly mentions NotebookLM

**Don't use for:**
- General knowledge queries (use web_search)
- Real-time information (NotebookLM is document-based)
- Code-specific queries without uploaded code docs

## Architecture

```
NotebookLM Provider
├── Auth Manager        # Google account authentication
├── Notebook Manager    # Library of saved notebooks
├── Question Engine     # Browser-automated querying
└── Response Parser     # Citation extraction and formatting
```

## Prerequisites

1. Google account with NotebookLM access
2. Chrome/Chromium browser installed
3. Python 3.8+ with pip
4. First-time auth setup (see Authentication section)

## Authentication

### First-Time Setup

1. Run: `python3 scripts/auth_manager.py --setup`
2. Chrome opens to Google login page
3. Log in with your Google account
4. Auth state persists in `data/browser_state/`
5. Subsequent queries use saved auth automatically

### Auth Refresh

If auth expires:
1. Run: `python3 scripts/auth_manager.py --refresh`
2. Re-authenticate in the browser
3. New auth state saved automatically

### Auth Status Check

```bash
python3 scripts/auth_manager.py --status
```

Returns: `authenticated` or `not_authenticated`

## Notebook Library

### Adding Notebooks

```bash
python3 scripts/notebook_manager.py --add "https://notebooklm.google.com/notebook/XXXXX" \
  --name "React API Docs" \
  --tags "react, frontend, api" \
  --description "Official React documentation for hooks and components"
```

### Listing Notebooks

```bash
python3 scripts/notebook_manager.py --list
```

### Smart Selection

The notebook selector automatically matches notebooks to queries based on:
1. Tag match with query keywords
2. Name match with query domain
3. Description relevance
4. Last-used recency

## Querying

### Basic Query

```bash
python3 scripts/ask_question.py --notebook "React API Docs" \
  --question "How does useEffect cleanup work?"
```

### Query with Context

```bash
python3 scripts/ask_question.py --notebook "React API Docs" \
  --question "How does useEffect cleanup work?" \
  --context "Building a real-time data subscription component"
```

### Response Format

```json
{
  "answer": "The cleanup function in useEffect...",
  "sources": [
    {
      "title": "useEffect - React",
      "excerpt": "If your Effect fetches something, the cleanup function should...",
      "url": "https://react.dev/reference/react/useEffect"
    }
  ],
  "confidence": "high",
  "notebook": "React API Docs"
}
```

## Browser Automation Details

### Why Real Chrome (Not Chromium)

- Cross-platform reliability
- Consistent browser fingerprinting
- Better anti-detection with Google services
- Existing Google session cookies work

### Patchright (Playwright Fork)

The scripts use Patchright (a Playwright fork) for browser automation:
- Better anti-detection than vanilla Playwright
- Maintains realistic browser behavior
- Handles Google's bot detection gracefully

### Interaction Patterns

- Realistic typing speeds (50-80ms per character)
- Natural mouse movements
- Random delays between actions (1-3 seconds)
- Page load waiting with timeout handling

## Error Handling

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `auth_expired` | Google session expired | Run auth refresh |
| `notebook_not_found` | Notebook URL invalid | Verify URL, re-add |
| `rate_limited` | Too many queries | Wait 60s, retry |
| `browser_crash` | Chrome process died | Auto-restart, retry |
| `no_answer` | NotebookLM couldn't answer | Rephrase question |

### Retry Logic

1. On transient error: wait 5s, retry (max 3 attempts)
2. On auth error: refresh auth, retry once
3. On permanent error: report to orchestrator as provider failure

## Data Storage

```
data/
├── library.json          # Notebook library with metadata
├── auth_info.json        # Authentication status
└── browser_state/        # Persistent browser session
```

## Quality Checks

- [ ] Auth status verified before querying
- [ ] Notebook exists in library before querying
- [ ] Response includes source citations
- [ ] Answer is actually from the notebook (not general knowledge)
- [ ] Browser session is healthy

## Failure Conditions

- Authentication fails after refresh attempt
- Notebook URL is invalid or inaccessible
- Rate limiting persists after backoff
- Browser automation fails repeatedly

## Success Conditions

- Query returns answer with citations
- Answer is grounded in notebook documents
- Response follows the provider output interface
- Auth state is healthy for subsequent queries
