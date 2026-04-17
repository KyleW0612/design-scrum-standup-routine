"""
BuildBetter → Claude Routine adapter.
Receives BuildBetter webhook payloads and fires the Claude Code Routine.
"""

import json
import os
import subprocess
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer


def get_token():
    """Read token from macOS Keychain, fall back to env var for hosted deployments."""
    try:
        result = subprocess.run(
            ["security", "find-generic-password", "-s", "claude-routine-design-scrum", "-w"],
            capture_output=True, text=True, check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return os.environ["ROUTINE_TOKEN"]


ROUTINE_URL = "https://api.anthropic.com/v1/claude_code/routines/trig_01PxsHNQWH7NU1p2WHjEzjyB/fire"
ROUTINE_TOKEN = get_token()
TITLE_FILTER = "design scrum"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)

        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            payload = {}

        title = (
            payload.get("title") or
            payload.get("call", {}).get("title") or
            payload.get("name") or
            ""
        ).lower()

        if TITLE_FILTER not in title:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"skipped: title does not match")
            return

        summary = payload.get("summary") or payload.get("transcript") or ""
        text = f"BuildBetter Design Scrum call received. Title: {title}. Summary: {summary[:2000]}"

        req = urllib.request.Request(
            ROUTINE_URL,
            data=json.dumps({"text": text}).encode(),
            headers={
                "Authorization": f"Bearer {ROUTINE_TOKEN}",
                "anthropic-beta": "experimental-cc-routine-2026-04-01",
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req) as resp:
                result = resp.read()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(result)
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(str(e).encode())

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    print(f"Listening on port {port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
