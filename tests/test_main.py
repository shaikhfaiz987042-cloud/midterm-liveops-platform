import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import main  # noqa: E402


class LiveOpsTests(unittest.TestCase):
    def test_health(self):
        payload = main.health_payload()
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["service"], "liveops-platform")

    def test_create_match(self):
        match, errors = main.create_match(
            {"home": "Pune", "away": "Goa", "home_score": 10, "away_score": 9})
        self.assertEqual(errors, [])
        self.assertEqual(match["status"], "live")

    def test_validation_rejects_negative_score(self):
        match, errors = main.create_match(
            {"home": "Pune", "away": "Goa", "home_score": -1})
        self.assertIsNone(match)
        self.assertTrue(any("home_score" in e for e in errors))

    def test_validation_requires_teams(self):
        _, errors = main.create_match({})
        self.assertGreaterEqual(len(errors), 2)

    def test_metrics_format(self):
        text = main.metrics_text()
        self.assertIn("http_requests_total", text)
        self.assertIn("live_matches", text)


if __name__ == "__main__":
    unittest.main()
