import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
import chairside
from chairside import EVENTS, Chair


class ChairTests(unittest.TestCase):
    def test_missed_call_waits_for_a_person(self):
        state = Chair().event("missed_call")
        self.assertEqual(state["mood"], "waiting")
        self.assertTrue(state["pending_approval"])

    def test_both_answers_clear_the_draft(self):
        for answer in (True, False):
            chair = Chair()
            chair.event("missed_call")
            self.assertIsNone(chair.decide(answer)["pending_approval"])

    def test_no_event_can_send_without_approval(self):
        for name in EVENTS:
            self.assertIs(Chair().event(name)["sends_without_approval"], False)

    def test_unknown_event_is_refused(self):
        with self.assertRaises(ValueError):
            Chair().event("send_everything")

    def test_log_is_capped(self):
        chair = Chair()
        for _ in range(60):
            chair.event("quiet_spell")
        self.assertEqual(len(chair.log), 50)


class HttpTests(unittest.TestCase):
    def setUp(self):
        chairside.chair = Chair()
        self.server = HTTPServer(("127.0.0.1", 0), chairside.H)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def call(self, path, method="GET"):
        url = f"http://127.0.0.1:{self.server.server_port}{path}"
        with urllib.request.urlopen(urllib.request.Request(url, method=method), timeout=5) as reply:
            return json.load(reply)

    def test_health(self):
        self.assertEqual(self.call("/health"), {"ok": True})

    def test_missed_call_then_reject(self):
        self.assertTrue(self.call("/event/missed_call", "POST")["pending_approval"])
        self.assertIn("binned", self.call("/decide/false", "POST")["message"])

    def test_page_lists_every_event(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.server.server_port}/", timeout=5) as reply:
            page = reply.read().decode()
        self.assertIn(json.dumps(list(EVENTS)), page)

    def test_unknown_event_is_400(self):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.call("/event/nope", "POST")
        self.assertEqual(caught.exception.code, 400)
        caught.exception.close()


if __name__ == "__main__":
    unittest.main()
