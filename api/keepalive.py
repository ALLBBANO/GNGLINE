# -*- coding: utf-8 -*-
"""
Supabase 무료 플랜 7일 비활성 자동 일시정지 방지용 (Vercel Cron 매일 1회)
- vercel.json crons 가 매일 01:17 UTC(= 10:17 KST)에 GET /api/keepalive 호출
- voc_records 건수만 확인(HEAD 요청, 내용 반환 없음)
- CRON_SECRET 환경변수가 있으면 Vercel이 보내는 Bearer 값 확인(선택)
"""
from http.server import BaseHTTPRequestHandler
from datetime import datetime, timezone
import json
import os

import requests

SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
CRON_SECRET = os.environ.get("CRON_SECRET", "")


class handler(BaseHTTPRequestHandler):
    def _reply(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        if CRON_SECRET and self.headers.get("authorization") != f"Bearer {CRON_SECRET}":
            return self._reply(401, {"ok": False})
        if not SUPABASE_URL or not SUPABASE_KEY:
            return self._reply(500, {"ok": False, "reason": "no-env"})
        try:
            r = requests.head(
                f"{SUPABASE_URL}/rest/v1/voc_records?select=*&limit=1",
                headers={
                    "apikey": SUPABASE_KEY,
                    "Authorization": f"Bearer {SUPABASE_KEY}",
                    "Prefer": "count=exact",
                },
                timeout=10,
            )
            if r.status_code >= 300:
                print(f"[keepalive] Supabase {r.status_code}", flush=True)
                return self._reply(500, {"ok": False})
        except Exception as e:
            print(f"[keepalive] error: {type(e).__name__}", flush=True)
            return self._reply(500, {"ok": False})
        return self._reply(200, {"ok": True, "at": datetime.now(timezone.utc).isoformat()})
