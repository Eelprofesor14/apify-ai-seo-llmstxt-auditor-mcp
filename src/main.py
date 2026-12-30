"""Apify PPE HTTP-only Actor: AI-SEO, llms.txt & JSON-LD Schema Auditor."""
from __future__ import annotations

import asyncio
from urllib.parse import urlparse
import httpx
from apify import Actor
from .auditor import evaluate_site_audit

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; AI-SEO-GEO-Auditor/1.0; "
        "+https://apify.com/eelprofesor14/ai-seo-llmstxt-schema-auditor)"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


async def audit_one(url: str, client: httpx.AsyncClient) -> dict:
    clean = url.strip() if url.strip().startswith(("http://", "https://")) else f"https://{url.strip()}"
    resp = await client.get(clean)
    if resp.status_code >= 400:
        return {
            "url": str(resp.url),
            "status": "http_error",
            "http_status": resp.status_code,
            "ai_seo_score": None,
            "recommendations": [
                f"Target returned HTTP {resp.status_code}. Verify public accessibility or bot rules."
            ],
        }
    parsed = urlparse(str(resp.url))
    origin = f"{parsed.scheme}://{parsed.netloc}"

    rob_r, llm_r, sm_r = await asyncio.gather(
        client.get(f"{origin}/robots.txt"),
        client.get(f"{origin}/llms.txt"),
        client.get(f"{origin}/sitemap.xml"),
        return_exceptions=True,
    )
    robots_txt = rob_r.text if isinstance(rob_r, httpx.Response) and rob_r.status_code == 200 else ""
    has_llms = isinstance(llm_r, httpx.Response) and llm_r.status_code == 200 and len(llm_r.text) > 20
    has_sm = (
        isinstance(sm_r, httpx.Response)
        and sm_r.status_code == 200
        and ("<urlset" in sm_r.text[:500] or "<sitemapindex" in sm_r.text[:500])
    )
    rec = evaluate_site_audit(str(resp.url), resp.text, dict(resp.headers), robots_txt, has_llms, has_sm)
    rec["status"] = "ok"
    rec["http_status"] = resp.status_code
    return rec


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        raw_urls = inp.get("urls") or inp.get("startUrls") or []
        if isinstance(raw_urls, str):
            raw_urls = [raw_urls]
        urls: list[str] = []
        for u in raw_urls:
            if isinstance(u, dict) and u.get("url"):
                urls.append(str(u["url"]).strip())
            elif str(u).strip():
                urls.append(str(u).strip())
        if not urls:
            # Safe public default so empty/prefilled test runs still SUCCEED cleanly
            urls = ["https://docs.python.org/3/", "https://apify.com/"]
        pushed = 0
        succeeded = 0
        failed = 0
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=15.0,
            headers=DEFAULT_HEADERS,
        ) as client:
            for u in urls:
                try:
                    rec = await audit_one(u, client)
                except Exception as exc:
                    Actor.log.warning(f"Audit failed for {u}: {exc}")
                    rec = {
                        "url": u,
                        "status": "fetch_error",
                        "http_status": None,
                        "ai_seo_score": None,
                        "error": str(exc)[:300],
                        "recommendations": [
                            "Request failed or timed out; verify domain DNS, TLS, and public reachability."
                        ],
                    }
                await Actor.push_data(rec)
                pushed += 1
                if rec.get("status") == "ok":
                    succeeded += 1
                    if hasattr(Actor, "charge"):
                        try:
                            await Actor.charge(event_name="site-audited", count=1)
                        except Exception:
                            pass
                else:
                    failed += 1
        await Actor.set_value(
            "SUMMARY",
            {"audited_sites": pushed, "succeeded": succeeded, "failed": failed},
        )


if __name__ == "__main__":
    asyncio.run(main())
