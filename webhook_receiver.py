#!/usr/bin/env python3
"""Minimal zero-dependency local webhook receiver for TapePulse TradingView HUD packets.

Receives closed-bar JSON packets (schema ``tapepulse-hud/v1``) directly from your own
TradingView alert webhook and saves them locally so Claude Code, Cursor, or a local
script can read them alongside TapePulse Remote MCP:

    packets/latest.json                       newest packet from any chart
    packets/latest/<MARKET>_<TF>.json         newest packet per market & timeframe
    packets/history.jsonl                     append-only log of all received packets

Security defaults:
  - Binds to ``127.0.0.1`` by default (expose via HTTPS tunnel like cloudflared).
  - Validates shared secret via constant-time ``hmac.compare_digest`` (query ``?token=...``
    or header ``X-Webhook-Token``).
  - Enforces bounded payload size (64 KiB) and strict ``schema == "tapepulse-hud/v1"``.
  - Writes ``latest*.json`` atomically so agents never read a half-written file.

Usage:
    python3 pine/webhook_receiver.py --port 8787 --token YOUR_SECRET
    cloudflared tunnel --url http://127.0.0.1:8787
    # TradingView Alert Webhook URL: https://<tunnel-host>/webhook?token=YOUR_SECRET
"""
from __future__ import annotations

import argparse
import hmac
import json
import os
import re
import threading
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

SCHEMA = "tapepulse-hud/v1"
MAX_BODY_BYTES = 64 * 1024
_STORE_LOCK = threading.Lock()


def safe_name(text: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", text.strip()).lstrip(".")
    return cleaned[:80] or "unknown"


def atomic_write_text(path: Path, text: str) -> None:
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{threading.get_ident()}.{uuid.uuid4().hex}.tmp")
    replaced = False
    try:
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, path)
        replaced = True
    finally:
        if not replaced:
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass


def validate_packet(raw: bytes) -> dict:
    if not raw or len(raw) > MAX_BODY_BYTES:
        raise ValueError("empty or oversized body")
    try:
        packet = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("body is not valid JSON") from exc
    if not isinstance(packet, dict) or packet.get("schema") != SCHEMA:
        raise ValueError(f"expected schema {SCHEMA}")
    return packet


def store_packet(out_dir: Path, packet: dict, *, received_at: str | None = None) -> Path:
    enriched = dict(packet)
    enriched["_received_at"] = received_at or datetime.now(timezone.utc).isoformat(timespec="seconds")

    market = str(enriched.get("market") or enriched.get("symbol") or "unknown")
    tf = str(enriched.get("timeframe") or "na")
    chart_key = safe_name(f"{market}_{tf}")

    pretty = json.dumps(enriched, indent=2) + "\n"
    history_line = json.dumps(enriched, separators=(",", ":")) + "\n"

    with _STORE_LOCK:
        out_dir.mkdir(parents=True, exist_ok=True)
        latest_dir = out_dir / "latest"
        latest_dir.mkdir(exist_ok=True)

        atomic_write_text(out_dir / "latest.json", pretty)
        per_chart = latest_dir / f"{chart_key}.json"
        atomic_write_text(per_chart, pretty)

        with (out_dir / "history.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(history_line)

    return per_chart


def build_handler(out_dir: Path, token: str) -> type[BaseHTTPRequestHandler]:
    class ReceiverHandler(BaseHTTPRequestHandler):
        def _reply(self, code: int, message: str) -> None:
            body = json.dumps({"ok": code == 200, "message": message}).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if urlparse(self.path).path == "/health":
                self._reply(200, "TapePulse HUD webhook receiver running")
            else:
                self._reply(404, "not found")

        def do_POST(self) -> None:
            url = urlparse(self.path)
            if url.path != "/webhook":
                self._reply(404, "not found")
                return

            if token:
                provided = self.headers.get("X-Webhook-Token") or parse_qs(url.query).get("token", [""])[0]
                if not hmac.compare_digest(provided.encode("utf-8"), token.encode("utf-8")):
                    self._reply(401, "unauthorized")
                    return

            try:
                length = int(self.headers.get("Content-Length") or "0")
            except ValueError:
                self._reply(400, "invalid content-length")
                return

            if length <= 0 or length > MAX_BODY_BYTES:
                self._reply(400, "empty or oversized body")
                return

            raw = self.rfile.read(length)
            try:
                packet = validate_packet(raw)
            except ValueError as exc:
                self._reply(400, str(exc))
                return

            try:
                store_packet(out_dir, packet)
            except OSError:
                self._reply(500, "failed to store packet")
                return
            print(
                f"[{datetime.now(timezone.utc).isoformat(timespec='seconds')}] "
                f"{packet.get('event')} {packet.get('state_code')}"
            )
            self._reply(200, "saved")

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            return

    return ReceiverHandler


class WebhookServer(ThreadingHTTPServer):
    request_queue_size = 64
    daemon_threads = True


def main() -> None:
    parser = argparse.ArgumentParser(description="Receive tapepulse-hud/v1 JSON packets from TradingView alerts.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8787, help="Bind port (default: 8787)")
    parser.add_argument("--token", default="", help="Shared secret checked against ?token=... or X-Webhook-Token")
    parser.add_argument("--out", default="packets", help="Directory where JSON packets are stored")
    args = parser.parse_args()

    out_dir = Path(args.out)
    if not args.token:
        print("WARNING: --token is empty. Always set a shared secret before exposing via an HTTPS tunnel.")
    handler_cls = build_handler(out_dir, args.token)
    print(f"Listening on http://{args.host}:{args.port}/webhook  (saving to {out_dir.resolve()})")
    WebhookServer((args.host, args.port), handler_cls).serve_forever()


if __name__ == "__main__":
    main()
