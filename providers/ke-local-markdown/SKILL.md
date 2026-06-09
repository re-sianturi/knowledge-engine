---
name: ke-local-markdown
description: "Use when querying local filesystem markdown files for source-grounded answers. Scans directories for .md files, builds cross-references, and answers questions from local knowledge bases. Provider for knowledge-engine."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [markdown, local, filesystem, provider, knowledge-engine]
    related_skills: [knowledge-engine, ke-notebook-selector]
---

# Knowledge Engine — Local Markdown Provider

Queries local filesystem markdown files for source-grounded answers. Scans directories, builds indexes, and provides citation-first responses from local knowledge bases.

## When to Use

- User has a local documentation directory
- Query about project-specific documentation
- Obsidian vault or similar markdown knowledge base
- Internal documentation not on GitHub

**Don't use for:**
- Files that don't exist locally
- Binary files (PDFs, images)
- Real-time web content

## Architecture

```
Local Markdown Provider
├── Directory Scanner    # Find .md files recursively
├── Markdown Parser      # Parse headers, links, content
├── Cross-Reference      # Build link graph
├── Index Builder        # Create searchable index
└── Query Engine         # Search and retrieve
```

## Prerequisites

1. Python 3.8+
2. Directory with markdown files
3. Read permissions on target directory

## Directory Scanning

### Auto-Discovery

The provider scans common locations:
1. `~/docs/` or `~/documents/`
2. Current project directory
3. Obsidian vault location (if configured)
4. User-specified paths

### Manual Path

```bash
python3 query_local.py --path "/path/to/docs" \
  --question "How does the auth system work?"
```

### Recursive Scan

Scans all `.md`, `.markdown`, `.mdx` files recursively. Ignores:
- `.git/` directories
- `node_modules/`
- Hidden directories (starting with `.`)
- Binary files

## Content Parsing

### Markdown Elements Extracted

| Element | Extraction Method |
|---------|------------------|
| Headers | Parse `#`, `##`, `###` etc. |
| Code Blocks | Extract fenced code blocks |
| Links | Parse `[text](url)` |
| Lists | Parse `- ` and `1. ` items |
| Tables | Parse markdown tables |
| Frontmatter | Parse YAML between `---` |

### Section-Based Retrieval

Instead of returning entire files, the provider returns relevant sections:
- The section matching the query
- Parent headers for context
- Related code blocks
- Linked sections (via cross-references)

## Querying

### Basic Query

```bash
python3 query_local.py --path "./docs" \
  --question "How do I configure the database?"
```

### Query with Filters

```bash
python3 query_local.py --path "./docs" \
  --question "How do I configure the database?" \
  --filter "*.md" \
  --exclude "archive/*"
```

### Response Format

```json
{
  "answer": "Database configuration is done via config.yaml...",
  "sources": [
    {
      "file": "docs/configuration/database.md",
      "section": "## Database Configuration",
      "excerpt": "Database configuration is done via config.yaml...",
      "line_range": [45, 67]
    }
  ],
  "cross_references": [
    {
      "from": "docs/configuration/database.md",
      "to": "docs/deployment/docker.md",
      "link_text": "Docker setup"
    }
  ]
}
```

## Cross-Reference Graph

The provider builds a link graph between markdown files:
- Internal links: `[text](./other-file.md)`
- Header links: `[text](./file.md#section)`
- Wiki links: `[[other-file]]` (Obsidian style)

This enables:
- Following related documentation
- Finding context for linked topics
- Discovering related sections

## Caching

- File index cached with modification time tracking
- Parsed content cached per file
- Cross-reference graph cached
- Cache invalidation on file change

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `path_not_found` | Directory doesn't exist | Verify path |
| `no_markdown_files` | No .md files in directory | Check path and filters |
| `permission_denied` | Can't read files | Check permissions |
| `parse_error` | Malformed markdown | Skip file, continue |

## Quality Checks

- [ ] Directory exists and is readable
- [ ] Markdown files were found
- [ ] Query returned relevant sections
- [ ] Sources include file paths and line numbers
- [ ] Cross-references are valid

## Failure Conditions

- Directory doesn't exist or is empty
- No markdown files match the query
- All files fail to parse
- Permission errors on all files

## Success Conditions

- Directory scanned successfully
- Relevant sections found
- Citations include file paths and sections
- Cross-references are resolved
