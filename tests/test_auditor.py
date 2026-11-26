import unittest
from src.auditor import evaluate_site_audit


class TestAiSeoAuditor(unittest.TestCase):
    def test_perfect_score_and_bot_detection(self) -> None:
        html = """<!DOCTYPE html><html><head>
        <title>Acme Industrial Automation — Enterprise B2B Sensors</title>
        <meta name="description" content="Acme Industrial Automation manufactures precision IoT sensors and edge controllers for manufacturing plants across North America and Europe.">
        <link rel="canonical" href="https://acme.io/">
        <script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"Acme"}</script>
        </head><body><h1>Enterprise B2B Sensors</h1></body></html>"""
        robots = "User-agent: GPTBot\nDisallow: /\nUser-agent: ClaudeBot\nAllow: /"
        res = evaluate_site_audit(
            "https://acme.io/",
            html,
            {"Strict-Transport-Security": "max-age=31536000"},
            robots_txt=robots,
            has_llms_txt=True,
            has_sitemap=True,
        )
        self.assertEqual(res["ai_seo_score"], 100)
        self.assertEqual(res["ai_crawler_policy"]["GPTBot"], "blocked")
        self.assertEqual(res["ai_crawler_policy"]["ClaudeBot"], "allowed")
        self.assertEqual(res["jsonld_types"], ["Organization"])


if __name__ == "__main__":
    unittest.main()
