"""Apify PPE HTTP-only Actor: AI-SEO, llms.txt & JSON-LD Schema Auditor."""
from __future__ import annotations

import asyncio
from urllib.parse import urlparse
import httpx
from apify import Actor
from .auditor import evaluate_site_audit


async def audit_one(url: str, client: httpx.AsyncClient) -> dict:
    clean = url.strip() if url.strip().startswith(("http://", "https://")) else f"https://{url.strip()}"
    resp = await client.get(clean)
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
    has_sm = isinstance(sm_r, httpx.Response) and sm_r.status_code == 200 and "<urlset" in sm_r.text[:500]
    return evaluate_site_audit(str(resp.url), resp.text, dict(resp.headers), robots_txt, has_llms, has_sm)


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        urls = [str(u).strip() for u in (inp.get("urls") or []) if str(u).strip()]
        if hasattr(Actor, "charge"):
            try:
                await Actor.charge(event_name="actor-start", count=1)
            except Exception:
                pass
        pushed = 0
        async with httpx.AsyncClient(follow_redirects=True, timeout=15.0) as client:
            for u in urls:
                try:
                    rec = await audit_one(u, client)
                    await Actor.push_data(rec)
                    pushed += 1
                    if hasattr(Actor, "charge"):
                        try:
                            await Actor.charge(event_name="site-audited", count=1)
                        except Exception:
                            pass
                except Exception as exc:
                    Actor.log.warning(f"Audit failed for {u}: {exc}")
        await Actor.set_value("SUMMARY", {"audited_sites": pushed})


if __name__ == "__main__":
    asyncio.run(main())
