---
name: ai-seo-llmstxt-schema-auditor
description: >-
  Audit websites for AI Search (GEO) and technical SEO readiness: checks
  GPTBot/ClaudeBot/PerplexityBot robots.txt rules, /llms.txt, agent manifests,
  Schema.org JSON-LD, OpenGraph, and security headers with a 0-100 score.
license: MIT
metadata:
  author: Eelprofesor14
  version: "1.0.0"
  apify_actor: eelprofesor14/ai-seo-llmstxt-schema-auditor
---

# AI Search (GEO), `llms.txt` & Technical SEO Auditor

Use this skill when the user wants to audit one or more websites for Generative Engine Optimization (GEO), AI crawler accessibility (`GPTBot`, `ClaudeBot`, `PerplexityBot`, `OAI-SearchBot`), `/llms.txt` availability, JSON-LD structured data, and security headers.

## Execution Instructions

Run `eelprofesor14/ai-seo-llmstxt-schema-auditor` via Apify MCP, API, or CLI:

```bash
apify call eelprofesor14/ai-seo-llmstxt-schema-auditor \
  --input='{"urls": ["https://example.com"]}' \
  --output-format=json
```

Or via HTTP API:
`POST https://api.apify.com/v2/acts/eelprofesor14~ai-seo-llmstxt-schema-auditor/run-sync-get-dataset-items`

## Presenting Results

Summarize each domain's overall readiness score (`0-100`), whether AI bots are blocked in `robots.txt`, whether `/llms.txt` exists, missing Schema.org/OpenGraph tags, and concrete remediation steps prioritized by impact.
