"""Pure deterministic evaluator for Technical SEO, JSON-LD, robots.txt AI bots & llms.txt."""
from __future__ import annotations

import json
import re
from bs4 import BeautifulSoup

AI_BOTS = ("GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended")


def parse_robots_ai_policy(robots_txt: str) -> dict[str, str]:
    policy = {b: "allowed" for b in AI_BOTS}
    if not robots_txt:
        return policy

    current_agents: list[str] = []
    for raw_line in robots_txt.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = [p.strip() for p in line.split(":", 1)]
        kl = k.lower()
        if kl == "user-agent":
            current_agents = [v]
        elif kl == "disallow" and v == "/":
            for ag in current_agents:
                for bot in AI_BOTS:
                    if ag.lower() in (bot.lower(), "*"):
                        policy[bot] = "blocked"
        elif kl == "allow" and v == "/":
            for ag in current_agents:
                for bot in AI_BOTS:
                    if ag.lower() == bot.lower():
                        policy[bot] = "allowed"
    return policy


def evaluate_site_audit(
    url: str,
    html: str,
    headers: dict[str, str],
    robots_txt: str = "",
    has_llms_txt: bool = False,
    has_sitemap: bool = False,
) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    desc_tag = soup.find("meta", attrs={"name": re.compile(r"^description$", re.I)})
    desc = str(desc_tag["content"]).strip() if desc_tag and desc_tag.get("content") else ""
    canon_tag = soup.find("link", attrs={"rel": re.compile(r"canonical", re.I)})
    canonical = str(canon_tag["href"]).strip() if canon_tag and canon_tag.get("href") else ""
    h1_count = len(soup.find_all("h1"))

    schema_types: list[str] = []
    for sc in soup.find_all("script", attrs={"type": re.compile(r"ld\+json", re.I)}):
        try:
            payload = json.loads(sc.string or sc.get_text() or "{}")
            nodes = payload if isinstance(payload, list) else [payload]
            for n in nodes:
                if isinstance(n, dict) and n.get("@type"):
                    schema_types.append(str(n["@type"]))
        except Exception:
            pass

    low_headers = {k.lower(): v for k, v in headers.items()}
    has_hsts = "strict-transport-security" in low_headers
    ai_bots = parse_robots_ai_policy(robots_txt)

    score = 0
    recs: list[str] = []
    if 15 <= len(title) <= 70:
        score += 15
    else:
        recs.append("Optimize <title> length between 15 and 70 characters.")
    if 50 <= len(desc) <= 170:
        score += 15
    else:
        recs.append("Add a unique meta description between 50 and 170 characters.")
    if h1_count == 1:
        score += 10
    else:
        recs.append(f"Use exactly one <h1> tag (found {h1_count}).")
    if canonical:
        score += 10
    else:
        recs.append("Declare a <link rel='canonical'> URL.")
    if schema_types:
        score += 20
    else:
        recs.append("Embed Schema.org application/ld+json structured data.")
    if has_llms_txt:
        score += 15
    else:
        recs.append("Publish /llms.txt for LLM & AI search citation discovery.")
    if has_sitemap:
        score += 10
    else:
        recs.append("Expose /sitemap.xml for search & AI crawlers.")
    if has_hsts:
        score += 5
    else:
        recs.append("Enable Strict-Transport-Security (HSTS) HTTPS header.")

    return {
        "url": url,
        "ai_seo_score": score,
        "title": title,
        "meta_description_length": len(desc),
        "h1_count": h1_count,
        "canonical": canonical,
        "jsonld_types": sorted(set(schema_types)),
        "has_llms_txt": has_llms_txt,
        "has_sitemap_xml": has_sitemap,
        "has_hsts": has_hsts,
        "ai_crawler_policy": ai_bots,
        "recommendations": recs,
    }
