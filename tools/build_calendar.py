#!/usr/bin/env python3
"""產生訂閱用日曆 calendar.ics（所有已公布開賣／釋票時間的場次）。

用法：python3 tools/build_calendar.py
資料讀自 index.html 的 CONCERTS；每次更新演出資料後重跑並一起提交。
"""
import os, re, sys
from datetime import datetime, timedelta, timezone

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_URL = "https://t.letsfei.com/"
KEEP_PAST_DAYS = 30  # 已過去的事件保留幾天

src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
UPDATED = re.search(r'var UPDATED = "([^"]+)"', src).group(1)


def field(line, key):
    m = re.search(r'[{,]' + key + r':"((?:[^"\\]|\\.)*)"', line)
    return m.group(1).replace('\\"', '"') if m else ""


concerts = []
for line in src.splitlines():
    if line.startswith('{id:"') and "artist:" in line:
        concerts.append({k: field(line, k) for k in
                         ["id", "artist", "title", "dateLabel", "venue", "city", "saleLabel", "saleISO",
                          "releaseISO", "releaseLabel", "platform", "url", "status", "price"]})


def esc(t):
    return t.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    """RFC 5545：每行最多 75 octets，續行以空白開頭。"""
    out, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        if len(cur) + len(b) > (75 if not out else 74):
            out.append(cur.decode("utf-8")); cur = b""
        cur += b
    out.append(cur.decode("utf-8"))
    return "\r\n ".join(out)


def utc(iso):
    return datetime.fromisoformat(iso).astimezone(timezone.utc)


def fmt(dt):
    return dt.strftime("%Y%m%dT%H%M%SZ")


now = datetime.now(timezone.utc)
cutoff = now - timedelta(days=KEEP_PAST_DAYS)
stamp = fmt(now)
lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//t.letsfei.com//Concert Sale Calendar//ZH-TW",
         "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
         "X-WR-CALNAME:演唱會開賣日曆（演唱會搶票日曆提醒）",
         "X-WR-CALDESC:" + esc(f"台灣演唱會開賣與釋票時間，資料更新 {UPDATED}，以官方公告為準。{SITE_URL}"),
         "X-WR-TIMEZONE:Asia/Taipei", "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H"]
count = 0
for c in concerts:
    if c["status"] == "cancelled":
        continue
    events = []
    if c["saleISO"]:
        events.append(("sale", c["saleISO"], "開賣", c["saleLabel"]))
    if c["releaseISO"]:
        events.append(("release", c["releaseISO"], "釋票", c["releaseLabel"] or c["saleLabel"]))
    for kind, iso, tag, label in events:
        start = utc(iso)
        if start < cutoff:
            continue
        desc = "\n".join([
            f"{c['title']}",
            f"{tag}：{label}",
            f"演出：{c['dateLabel']}｜{c['venue']}（{c['city']}）",
            f"票價：{c['price']}",
            f"平台：{c['platform']}",
            f"官方連結：{c['url'] or '尚未公布'}",
            f"詳情：{SITE_URL}concert/{c['id']}/",
            f"資料更新 {UPDATED}，以官方公告為準。",
        ])
        lines += ["BEGIN:VEVENT", f"UID:{c['id']}-{kind}@t.letsfei.com", f"DTSTAMP:{stamp}",
                  f"DTSTART:{fmt(start)}", f"DTEND:{fmt(start + timedelta(minutes=30))}",
                  "SUMMARY:" + esc(f"【{tag}】{c['artist']}｜{c['platform']}"),
                  "DESCRIPTION:" + esc(desc),
                  "LOCATION:" + esc(c["platform"]),
                  "URL:" + (c["url"] or f"{SITE_URL}concert/{c['id']}/"),
                  "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + esc(f"{c['artist']} 明天{tag}"), "TRIGGER:-P1D", "END:VALARM",
                  "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + esc(f"{c['artist']} 10 分鐘後{tag}"), "TRIGGER:-PT10M", "END:VALARM",
                  "END:VEVENT"]
        count += 1
lines.append("END:VCALENDAR")
open(os.path.join(ROOT, "calendar.ics"), "w", encoding="utf-8", newline="").write("\r\n".join(fold(l) for l in lines) + "\r\n")
print(f"calendar.ics: {count} events (updated {UPDATED})")
