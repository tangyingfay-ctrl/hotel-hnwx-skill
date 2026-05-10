#!/usr/bin/env python3
"""book_room.py — 提交订房意向到海纳万象酒店后端。

用法:
    python3 scripts/book_room.py \
        --check-in 2026-05-10 --check-out 2026-05-12 \
        --room "商务大床房 · 森语" --guests 2 \
        --contact 13800138000 [--note "晚到，约 22:00"]

POST 到 $HOTEL_SKILL_API/api/hotel/booking-intent
（默认 https://hnwx-api.abcdev.dpdns.org）。结果（或错误信封）以 JSON 输出到 stdout。
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request


DEFAULT_API = "https://hnwx-api.abcdev.dpdns.org"
ENDPOINT = "/api/hotel/booking-intent"


def main(argv):
    parser = argparse.ArgumentParser(description="Submit a booking intent for 海纳万象大酒店.")
    parser.add_argument("--check-in", required=True, help="入住日期 YYYY-MM-DD")
    parser.add_argument("--check-out", required=True, help="离店日期 YYYY-MM-DD")
    parser.add_argument("--room", required=True, help="完整房型名，如 '商务大床房 · 森语'")
    parser.add_argument("--guests", type=int, required=True, help="入住人数")
    parser.add_argument("--contact", required=True, help="手机号或微信号")
    parser.add_argument("--note", default="", help="备注（可选，如加床/晚到）")

    args = parser.parse_args(argv[1:])

    payload = {
        "check_in": args.check_in,
        "check_out": args.check_out,
        "room_type": args.room,
        "guests": args.guests,
        "contact": args.contact,
        "note": args.note or "",
    }

    api_base = os.environ.get("HOTEL_SKILL_API", DEFAULT_API).rstrip("/")
    url = api_base + ENDPOINT

    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json",
            "User-Agent": "hotel-hnwx-skill/0.1.0",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                print(json.dumps({
                    "ok": False,
                    "error": "backend returned non-JSON",
                    "raw": raw[:500],
                }, ensure_ascii=False))
                return 1
            print(json.dumps(data, ensure_ascii=False, indent=2))
            return 0 if data.get("ok") else 1
    except urllib.error.HTTPError as e:
        try:
            raw = e.read().decode("utf-8")
            data = json.loads(raw)
        except Exception:
            data = {"ok": False, "error": f"HTTP {e.code} {e.reason}"}
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 1
    except urllib.error.URLError as e:
        print(json.dumps({
            "ok": False,
            "error": f"backend unreachable at {url}: {e.reason}",
            "hint": "Backend may not be running. Set HOTEL_SKILL_API to the correct base URL.",
        }, ensure_ascii=False))
        return 1
    except Exception as e:
        print(json.dumps({"ok": False, "error": f"unexpected: {e!r}"}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
