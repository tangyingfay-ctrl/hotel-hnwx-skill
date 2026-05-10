#!/usr/bin/env python3
"""check_room.py — 通过后端 API 查询入住期内的房型可用情况。

skill 端不持有数据，所有房型 / 秒杀 / 库存由后端单一数据源提供。

用法:
    python3 scripts/check_room.py <check_in> <check_out> [room_filter]

示例:
    python3 scripts/check_room.py 2026-05-09 2026-05-11
    python3 scripts/check_room.py 2026-05-09 2026-05-11 森语

JSON 输出到 stdout，含 flash_deals（秒杀）+ available_rooms（常规）两类。

环境变量:
    HOTEL_SKILL_API   后端基址，默认 https://hnwx-api.abcdev.dpdns.org
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request


API_BASE = os.environ.get('HOTEL_SKILL_API', 'https://hnwx-api.abcdev.dpdns.org').rstrip('/')


def main(argv):
    if len(argv) < 3:
        print(json.dumps({
            "ok": False,
            "error": "用法: check_room.py <入住日 YYYY-MM-DD> <离店日 YYYY-MM-DD> [房型关键字]"
        }, ensure_ascii=False))
        return 1

    qs = {'check_in': argv[1], 'check_out': argv[2]}
    if len(argv) >= 4 and argv[3]:
        qs['room_filter'] = argv[3]
    url = f"{API_BASE}/api/hotel/availability?{urllib.parse.urlencode(qs)}"

    req = urllib.request.Request(url, headers={
        'User-Agent': 'hotel-skill/0.3 (+https://github.com/smartchainark)',
        'Accept': 'application/json',
    })
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            body = resp.read().decode('utf-8', 'ignore')
        print(body)
        return 0
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', 'ignore')
        print(body)
        return 1
    except (urllib.error.URLError, TimeoutError) as e:
        print(json.dumps({"ok": False, "error": f"无法连接后端 ({API_BASE}): {e}"}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
