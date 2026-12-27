#!/usr/bin/env python3
"""每日輕量檢查：列出今天需要補查的場次（只讀資料，不改任何檔案）。

用法：python3 tools/daily_check.py [YYYY-MM-DDTHH:MM]   # 預設現在（台灣時間）
選出：
  A. 過去 26 小時內開賣或釋票、狀態仍是 upcoming/onsale 的場次 → 查開賣結果（完售／釋票／加場）
  B. 未來 3 天內開賣、但狀態 tba 或缺售票連結／票價的場次，以及開賣時間未定、
     但 saleLabel 寫的日期在前後 1 天內的場次 → 查是否已公布
沒有任何場次時印出「NONE」，排程看到就直接結束、不搜尋。
"""
import json, os, re, subprocess, sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TW = timezone(timedelta(hours=8))
src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
js = re.search(r"var CONCERTS = (\[[\s\S]*?\n\]);", src).group(1)
C = json.loads(subprocess.run(["node", "-e", "process.stdout.write(JSON.stringify(" + js + "))"],
                              capture_output=True, text=True, check=True).stdout)
now = datetime.fromisoformat(sys.argv[1]).replace(tzinfo=TW) if len(sys.argv) > 1 else datetime.now(TW)

def when(c, key="saleISO"):
    s = c.get(key)
    if not s:
        return None
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=TW)

A, B = [], []
for c in C:
    if c.get("status") in ("cancelled", "soldout"):
        continue
    d = when(c)
    if not d:
        # 開賣時間未定（無 saleISO）：從 saleLabel 抓「M/D」日期，前後 1 天內就補查
        for m, dd in re.findall(r"(\d{1,2})/(\d{1,2})", c.get("saleLabel", "")):
            for y in (now.year, now.year + 1):
                try:
                    x = datetime(y, int(m), int(dd), tzinfo=TW)
                except ValueError:
                    continue
                if now - timedelta(days=1) <= x <= now + timedelta(days=1) and c not in B:
                    B.append(c)
        continue
    if now - timedelta(hours=26) <= d <= now and c.get("status") in ("upcoming", "onsale", "partial"):
        A.append(c)
    elif now < d <= now + timedelta(days=3) and (
            c.get("status") == "tba" or not c.get("url") or not c.get("minPrice")):
        B.append(c)
    r = when(c, "releaseISO")
    if r and now - timedelta(hours=26) <= r <= now and c not in A:
        A.append(c)

if not A and not B:
    print("NONE")
    sys.exit(0)
for tag, L, what in (("A", A, "查開賣結果"), ("B", B, "查是否已公布開賣細節")):
    for c in L:
        print(f"{tag}｜{c['id']}｜{c['artist']}｜{c['venue']}｜開賣 {c.get('saleLabel','')}｜平台 {c.get('platform','')}｜{c.get('url') or '無連結'}｜{what}")
