---
name: ke-evidence-validator
description: "Use when validating the quality and trustworthiness of research evidence. Checks source existence, claim support, fabrication detection, and assigns confidence tiers. Quality gate for knowledge-engine evidence."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [validation, evidence, quality, fabrication-detection, knowledge-engine]
    related_skills: [knowledge-engine, ke-research-loop, ke-contradiction-checker]
---

# Knowledge Engine — Evidence Validator

Validates evidence quality, detects fabrication, verifies source existence, and assigns confidence tiers. The quality gate that ensures only trustworthy evidence reaches synthesis.

## When to Use

- After research loop captures raw evidence
- Before contradiction checking
- Before synthesis begins
- In all modes except fast

**Don't use for:**
- fast mode (evidence is accepted without validation)
- Evidence that's already been validated in this session

## Core Principle

**If you can't verify it exists, don't include it.** Fabrication detection is the most critical function. An API endpoint that doesn't exist is worse than no answer at all.

## Workflow

### Input

```
evidence_artifacts: list    # Raw evidence from research loop
```

### Process

For each evidence artifact:

1. **Source Verification** — Does the source actually exist?
2. **Claim Support** — Does the cited excerpt actually support the claim?
3. **Fabrication Detection** — Is any part of this evidence invented?
4. **Currency Check** — Is this evidence current?
5. **Confidence Assignment** — Assign tier_1, tier_2, or tier_3
6. **Flag Issues** — Mark any problems found

### Output

```
validated_evidence: list    # Evidence that passed validation
flagged_evidence: list      # Evidence with issues
rejected_evidence: list     # Evidence that failed validation
validation_report: object   # Summary of validation results
```

## Validation Checks

### Check 1: Source Verification

| Source Type | Verification Method |
|-------------|-------------------|
| URL | Check if URL is accessible (web_extract or browser) |
| Documentation | Verify the doc page exists |
| Source code | Verify the file/function exists |
| API endpoint | Check if endpoint is documented |
| Research paper | Verify paper exists (DOI, arxiv ID) |

**If source cannot be verified:** Flag as `source_unverified`, reduce confidence by one tier.

### Check 2: Claim Support

For each evidence artifact:
1. Read the cited excerpt
2. Determine what claim it actually supports
3. Compare with the claim being made
4. If mismatch → flag as `claim_mismatch`

**Example:**
- Claim: "The function returns a Promise"
- Excerpt: "This function handles async operations"
- Issue: Excerpt doesn't explicitly say "Promise" — flag for review

### Check 3: Fabrication Detection

Red flags that indicate possible fabrication:
- API endpoint not found in official documentation
- Function/method name doesn't exist in the codebase
- Version number that doesn't exist
- URL that returns 404
- Citation to a paper that can't be found
- Configuration option that's not documented

**If fabrication detected:** Move to `rejected_evidence`. Log the specific fabrication.

### Check 4: Currency Check

| Indicator | Currency Status |
|-----------|----------------|
| Documentation updated < 6 months ago | Current |
| Documentation updated 6-12 months ago | Possibly outdated |
| Documentation updated > 12 months ago | Likely outdated |
| References deprecated API | Outdated |
| Version-specific info for old version | Outdated |

**If outdated:** Flag as `possibly_outdated`, keep but note in metadata.

### Check 5: Confidence Assignment

```
if source_type in [official_docs, source_code, api_spec]:
    confidence = tier_1
elif source_type in [community_docs, expert_blog, high_vote_so]:
    confidence = tier_2
elif source_type in [single_blog, forum, unverified]:
    confidence = tier_3
else:
    confidence = tier_3  # Default to lowest
```

Adjustments:
- Source unverified → downgrade one tier
- Fabrication detected → reject entirely
- Outdated → downgrade one tier
- Multiple corroborating sources → upgrade one tier (max tier_1)

## Fabrication Patterns to Detect

### API Fabrication
- Endpoint path follows a pattern but isn't documented
- HTTP method not listed in API spec
- Parameter names that look plausible but aren't real

### Code Fabrication
- Function name that sounds right but doesn't exist
- Import path that's close but wrong
- Configuration key that's plausible but undocumented

### Citation Fabrication
- Paper title that sounds real but isn't published
- Blog post URL that follows site patterns but 404s
- Expert quote that can't be sourced

## Quality Checks

- [ ] All evidence artifacts processed
- [ ] Source verification attempted for all tier_1 claims
- [ ] Fabrication detection applied to all evidence
- [ ] Confidence tiers correctly assigned
- [ ] Flagged evidence includes specific issue description
- [ ] Rejected evidence includes rejection reason

## Failure Conditions

- More than 50% of evidence fails validation
- Fabrication detected in evidence marked as tier_1
- Source verification fails for critical evidence

## Success Conditions

- All evidence has assigned confidence tier
- Fabrication detection has been applied
- Issues are flagged with specific descriptions
- Validation report is complete
