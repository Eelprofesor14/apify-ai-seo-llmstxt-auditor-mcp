# AI Search (GEO), `llms.txt`, JSON-LD & Technical SEO Auditor (MCP-Ready)

Zero-browser HTTP-only Apify Pay-Per-Event Actor (`256 MB` RAM) that audits websites for AI Search (GEO) readiness: `GPTBot`, `ClaudeBot`, `PerplexityBot`, and `Google-Extended` `robots.txt` policies, `/llms.txt` discovery, Schema.org `JSON-LD`, `/sitemap.xml`, `HSTS`, and core technical SEO tags with a deterministic `0–100` score.

## Pricing

- **Event:** `site-audited` — **`$0.005` per successfully audited website (`$5.00 / 1,000 audits`)**.
- Failed requests or HTTP `>= 400` responses push a structured error record (`status: "http_error"` / `"fetch_error"`) and are **not** charged.

## What It Extracts

- `url`, `status` (`ok`, `http_error`, `fetch_error`), `http_status`
- `ai_seo_score` (`0–100`, or `null` when unreachable)
- `title`, `meta_description_length`, `h1_count`, `canonical`
- `jsonld_types` (parsed from `<script type="application/ld+json">`)
- `has_llms_txt`, `has_sitemap_xml` (supports `<urlset>` and `<sitemapindex>`), `has_hsts`
- `ai_crawler_policy` (`GPTBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`: `"allowed"` / `"blocked"`)
- `recommendations` (actionable remediation list)

## Input Example

```json
{
  "urls": [
    "https://docs.python.org/3/",
    "https://stripe.com/",
    "https://apify.com/"
  ]
}
```

## Sample Output

```json
{
  "url": "https://acme.io/",
  "status": "ok",
  "http_status": 200,
  "ai_seo_score": 100,
  "title": "Acme Industrial Automation — Enterprise B2B Sensors",
  "meta_description_length": 139,
  "h1_count": 1,
  "canonical": "https://acme.io/",
  "jsonld_types": ["Organization"],
  "has_llms_txt": true,
  "has_sitemap_xml": true,
  "has_hsts": true,
  "ai_crawler_policy": {
    "GPTBot": "blocked",
    "ClaudeBot": "allowed",
    "PerplexityBot": "allowed",
    "Google-Extended": "allowed"
  },
  "recommendations": []
}
```

## MCP Integration

Connect directly to Claude, Cursor, Windsurf, or Antigravity through [Apify's MCP Server](https://docs.apify.com/platform/integrations/mcp) using this Actor ID:

```text
eelprofesor14/ai-seo-llmstxt-schema-auditor
```

Or use the included `agensi-skill/SKILL.md` for agentic workflows.

## Scoring Breakdown (100 points)

| Check | Points |
|:------|------:|
| `<title>` length `15–70` chars | 15 |
| Meta description `50–170` chars | 15 |
| Exactly one `<h1>` | 10 |
| `<link rel="canonical">` present | 10 |
| Schema.org `application/ld+json` present | 20 |
| `/llms.txt` found (`HTTP 200`, `> 20` bytes) | 15 |
| `/sitemap.xml` found (`<urlset>` or `<sitemapindex>`) | 10 |
| `Strict-Transport-Security` header present | 5 |
