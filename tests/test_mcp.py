import hashlib
import json
from pathlib import Path
import unittest

from gway_android_ops import android_execution_contract as contract


class MCP(unittest.TestCase):
    def test_provider_catalog(self):
        tools = json.loads(Path(__file__).with_name("catalog.json").read_text())
        raw = json.dumps(tools, sort_keys=True, separators=(",", ":")).encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "7e3136533f331afaacf1fbd5a041fec799d23d1e400cd8e3bf716886fcf7963f")
        self.assertEqual(len({t["name"] for t in tools}), 16)
        self.assertEqual({t["name"] for t in tools if not t["annotations"]["readOnlyHint"]},
                         {"key", "text", "tap", "swipe", "tap_target",
                          "scenario_run", "scenario_reconcile"})
        for tool in tools:
            schema = tool["inputSchema"]
            self.assertFalse(schema["additionalProperties"])
            self.assertFalse({"principal", "verified_principal", "node", "serial"} &
                             schema["properties"].keys())

    def test_uncertain_mutation_requires_reconciliation(self):
        op, invocation = "a" * 32, "b" * 32
        result = contract.uncertain_result({"operation_id": op, "text": "synthetic"},
                                           invocation, "provider_timeout")
        self.assertEqual(json.loads(result["content"][0]["text"]), {
            "status": "uncertain", "error": "provider_timeout", "retryable": False,
            "reconciliation_required": True, "operation_id": op, "invocation_id": invocation})
