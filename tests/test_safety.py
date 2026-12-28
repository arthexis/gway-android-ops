import hashlib
import json
from pathlib import Path
import unittest

from gway_android_ops import android_execution_contract as c


class Safety(unittest.TestCase):
    def test_remote_parity(self):
        self.assertEqual(hashlib.sha256(Path(c.__file__).read_bytes()).hexdigest(),
                         "e4db45c13e0fbfc972fe8633bb745a5014199ed5e2f8a1065fe26e272e157c1f")
        self.assertEqual((c.RUN_SECONDS, c.STDIO_SECONDS, c.SSH_SECONDS), (40, 50, 65))

    def test_untrusted_ids_do_not_escape(self):
        for bad in [None, True, "f"*31, "0"*33, "A"*32, "0"*32+"\n", "private"]:
            result = c.uncertain_result({"operation_id": bad}, bad, "timeout")
            body = json.loads(result["content"][0]["text"])
            self.assertNotIn("operation_id", body)
            self.assertNotIn("invocation_id", body)
            self.assertFalse(body["retryable"])

    def test_deadline_cleanup(self):
        now = [0]
        with c.budget(clock=lambda: now[0], claim="outer"):
            now[0] = 39
            self.assertEqual(c.limit_timeout(5), 1)
            with self.assertRaises(c.DeadlineExceeded):
                with c.budget(seconds=1, clock=lambda: now[0], claim="inner"):
                    now[0] += 1
                    c.limit_timeout(1)
            self.assertEqual(c.operation(), "outer")
            with self.assertRaises(c.DeadlineExceeded):
                c.limit_timeout(1)
        self.assertIsNone(c.operation())
        self.assertIsNone(c.remaining())
