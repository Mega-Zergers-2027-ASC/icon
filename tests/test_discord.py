"""Exercise the inline notification step with a mock Discord connection."""
import io
import json
import os
from pathlib import Path
import textwrap
import unittest
from unittest.mock import patch

WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/review.yml"
STEP = textwrap.dedent(WORKFLOW.read_text().split("shell: python\n        run: |\n", 1)[1])
USER = "123456789012345678"


class DiscordTests(unittest.TestCase):
    def setUp(self):
        self.env = {
            "REVIEWER": "GalenoJiao", "PR": "7", "GITHUB_REPOSITORY": "example/icon",
            "WEBHOOK": "https://discord.com/api/webhooks/123/example",
            "IDS": json.dumps({"galenojiao": USER, "other": "987654321098765432"}),
        }
        mock = patch("http.client.HTTPSConnection")
        self.connection = mock.start().return_value
        self.addCleanup(mock.stop)
        self.response = self.connection.getresponse.return_value
        self.response.status = 200
        self.response.read.return_value = json.dumps({"mentions": [{"id": USER}]})

    def notify(self):
        with patch.dict(os.environ, self.env, clear=True), patch("sys.stdout", io.StringIO()):
            exec(STEP, {})

    def test_single_reviewer(self):
        self.notify()
        self.connection.request.assert_called_once()
        method, path, data, _ = self.connection.request.call_args.args
        self.assertEqual((method, path), ("POST", "/api/webhooks/123/example?wait=true"))
        body = json.loads(data)
        self.assertEqual(body["allowed_mentions"], {"parse": [], "users": [USER]})
        self.assertEqual(body["content"], f"<@{USER}> Please review ICON PR #7 — https://github.com/example/icon/pull/7")

    def test_skip_unconfigured(self):
        for ids in ["", "{}"]:
            self.env["IDS"] = ids
            with self.assertRaises(SystemExit) as reason:
                self.notify()
            self.assertEqual(reason.exception.code, 0)
        self.connection.request.assert_not_called()

    def test_reject_invalid_or_shared_ids(self):
        for ids in ["bad", '{"galenojiao":"@everyone"}', json.dumps({"GalenoJiao": USER, "other": USER})]:
            self.env["IDS"] = ids
            with self.assertRaisesRegex(SystemExit, "::error::"):
                self.notify()
        self.connection.request.assert_not_called()

    def test_unconfirmed_mention(self):
        self.response.read.return_value = '{"mentions":[]}'
        with self.assertRaisesRegex(SystemExit, "did not confirm"):
            self.notify()

    def test_http_error(self):
        self.response.status = 404
        with self.assertRaisesRegex(SystemExit, "HTTP 404"):
            self.notify()
