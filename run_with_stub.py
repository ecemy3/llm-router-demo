"""Runs llm_router.py against a local stub server. No API keys, no cost.

The stub always returns HTTP 500 for Anthropic calls and a fixed answer for OpenAI calls.
"""
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CALLS = []
STATUS = {"anthropic": 500, "openai": 200}


class Stub(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        provider = "anthropic" if "messages" in self.path else "openai"
        CALLS.append(provider)
        status = STATUS[provider]
        if status == 200:
            body = {
                "id": "stub", "object": "chat.completion", "created": 0, "model": "stub",
                "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": "Stub answer."}}],
                "usage": {"prompt_tokens": 12, "completion_tokens": 3, "total_tokens": 15},
            }
        else:
            body = {"error": {"type": "api_error", "message": "stub failure"}}
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Stub)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"
os.environ.update(
    ANTHROPIC_API_KEY="stub", OPENAI_API_KEY="stub",
    ANTHROPIC_BASE_URL=base, ANTHROPIC_API_BASE=base,
    OPENAI_BASE_URL=base + "/v1", OPENAI_API_BASE=base + "/v1",
    NO_PROXY="127.0.0.1", no_proxy="127.0.0.1", LITELLM_LOCAL_MODEL_COST_MAP="True",
)

from llm_router import route_request  # noqa: E402

if __name__ == "__main__":
    print(route_request("summarization", "Summarize this in one sentence: ..."))
