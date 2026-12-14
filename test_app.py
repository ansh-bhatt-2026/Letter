import unittest

from app import app


class LetterAppTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_health(self):
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json(), {"ok": True})

    def test_home_renders_examples(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        body = resp.get_data(as_text=True)
        self.assertIn("the shop volunteers", body)
        self.assertIn("Jordan", body)

    def test_missing_fields_returns_400(self):
        resp = self.client.post("/", data={"recipient": "Alex", "sender": "", "note": "Hi"})
        self.assertEqual(resp.status_code, 400)
        self.assertIn("Recipient, sender, and a note are required.", resp.get_data(as_text=True))

    def test_normal_note_renders_card(self):
        resp = self.client.post(
            "/",
            data={
                "recipient": "Alex",
                "sender": "Sam",
                "note": "Thanks for organizing the club workshop!",
            },
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.get_data(as_text=True)
        self.assertIn("Your card", body)
        self.assertIn("Dear Alex,", body)
        self.assertIn("Thanks for organizing the club workshop!", body)
        self.assertIn("— Sam", body)

    def test_ssti_is_not_evaluated(self):
        resp = self.client.post(
            "/",
            data={
                "recipient": "Alex",
                "sender": "Sam",
                "note": "{{ 7*7 }} {{ config['DESK_CODE'] }}",
            },
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.get_data(as_text=True)
        self.assertNotIn("49", body)
        self.assertNotIn("LETTER-8830", body)
        self.assertIn("{{ 7*7 }}", body)

    def test_xss_is_escaped(self):
        resp = self.client.post(
            "/",
            data={
                "recipient": "<script>alert(1)</script>",
                "sender": "<b>Sam</b>",
                "note": "<img src=x onerror=alert(1)>",
            },
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.get_data(as_text=True)
        self.assertNotIn("<script>alert(1)</script>", body)
        self.assertNotIn("<img src=x onerror=alert(1)>", body)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", body)
        self.assertIn("&lt;img src=x onerror=alert(1)&gt;", body)


if __name__ == "__main__":
    unittest.main()
