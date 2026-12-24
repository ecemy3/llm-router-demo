"""Failure cases for the router. Runs offline: python -m unittest -v"""
import unittest
from unittest.mock import patch

import run_with_stub as stub  # starts the server and sets fake keys
import litellm


@patch("llm_router.time.sleep", lambda seconds: None)
class RouterTest(unittest.TestCase):
    def call(self, anthropic, openai, task="coding"):
        stub.CALLS.clear()
        stub.STATUS.update(anthropic=anthropic, openai=openai)
        return stub.route_request(task, "hello")

    def test_falls_back_after_two_attempts(self):
        for status in (429, 500, 529):
            self.assertEqual(self.call(status, 200), "Stub answer.")
            self.assertEqual(stub.CALLS, ["anthropic", "anthropic", "openai"])

    def test_invalid_key_is_not_retried(self):
        with self.assertRaises(litellm.AuthenticationError):
            self.call(401, 200)
        self.assertEqual(stub.CALLS, ["anthropic"])

    def test_every_model_failing_raises(self):
        with self.assertRaises(RuntimeError):
            self.call(500, 500)
        self.assertEqual(stub.CALLS, ["anthropic", "anthropic", "openai", "openai"])


if __name__ == "__main__":
    unittest.main()
