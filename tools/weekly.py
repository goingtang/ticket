#!/usr/bin/env python3
"""產生「本週開賣總覽」草稿（不會直接發布）。

用法：
  python3 tools/weekly.py                 # 從今天（台灣時間）起算 21 天
  python3 tools/weekly.py 2027-01-03 14   # 指定起日與天數

輸出：
  content/articles/weekly-sales-<起日>.html       文章草稿（draft: true）
  content/articles/weekly-sales-<起日>.social.md  FB／IG／Threads 草稿
草稿內的 TODO 改寫完、把 draft 改成 false 才會發布；有 TODO 殘留時 gen_pages.py 會拒絕發布。
數字一律取自 index.html 的 CONCERTS，請先更新資料再產生草稿。
"""
import json, os, re, subprocess, sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TW = timezone(timedelta(hours=8))
WEEK = "一二三四五六日"
SITE_URL = "https://t.letsfei.com/"

src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
UPDATED = re.search(r'var UPDATED = "([^"]+)"', src).group(1)
js = re.search(r"var CONCERTS = (\[[\s\S]*?\n\]);", src).group(1)
C = json.loads(subprocess.run(["node", "-e", "process.stdout.write(JSON.stringify(" + js + "))"],
                              capture_output=True, text=True, check=True).stdout)

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
start = datetime.fromisoformat(ARGS[0]).replace(tzinfo=TW) if ARGS else \
    datetime.now(TW).replace(hour=0, minute=0, second=0, microsecond=0)
days = int(ARGS[1]) if len(ARGS) > 1 else 21
end = start + timedelta(days=days)
E = lambda t: (t or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
md = lambda d: f"{d.month}/{d.day}"

# ---- 資料檢查 ----
warn = []
upd = datetime.strptime(UPDATED, "%Y/%m/%d").replace(tzinfo=TW)
if (datetime.now(TW) - upd).days > 3:
    warn.append(f"資料更新日 {UPDATED} 已超過 3 天，請先核對各場最新公告再產生草稿。")
for c in C:
    if c.get("status") == "upcoming" and c.get("saleISO") and datetime.fromisoformat(c["saleISO"]) < datetime.now(TW):
        warn.append(f"{c['artist']}：開賣時間已過但狀態仍是 upcoming，請查開賣結果（完售／已開賣）。")

# ---- 區間內的開賣／釋票 ----
events = []
for c in C:
    if c.get("status") == "cancelled":
        continue
    for kind, iso, label in (("開賣", c.get("saleISO"), c.get("saleLabel")), ("釋票", c.get("releaseISO"), c.get("releaseLabel"))):
        if iso:
            t = datetime.fromisoformat(iso).astimezone(TW)
            if start <= t < end:
                events.append((t, kind, c))
events.sort(key=lambda e: e[0])
pending = [c for c in C if c.get("status") == "tba" or not c.get("saleISO")]

if not events:
    warn.append("區間內沒有已公布時間的開賣，考慮拉長天數或改寫成「即將公布」主題。")

groups = {}
for t, kind, c in events:
    groups.setdefault(t.date(), []).append((t, kind, c))


def item(t, kind, c):
    note = (c.get("note") or "").split("。")[0]
    return (f'<p><b><a href="../../concert/{c["id"]}/">{E(c["artist"])}</a></b>（{kind} {t:%H:%M}）：'
            f'{E(c["dateLabel"])} {E(c["venue"])}，{E(c["platform"])}，票價 {E(c["price"])}。'
            f'售票：{E(c["saleLabel"])}。' + (f'{E(note)}。' if note else "") + "</p>")


sections = []
for d, items in groups.items():
    head = f"{d.month}/{d.day}（{WEEK[d.weekday()]}）" + ("：" + "、".join(dict.fromkeys(c["artist"] for _, _, c in items)))
    sections.append(f"<h2>{E(head)}</h2>\n" + "\n".join(item(*x) for x in items))
if pending:
    sections.append("<h2>還沒公布開賣時間，先追蹤</h2>\n<ul>\n" + "\n".join(
        f'<li><a href="../../concert/{c["id"]}/">{E(c["artist"])}</a>：{E(c["dateLabel"])} {E(c["venue"])}；{E(c["saleLabel"])}</li>'
        for c in pending) + "\n</ul>")

names = list(dict.fromkeys(c["artist"].split(" ")[0] for _, _, c in events))[:4]
rng = f"{md(start)}～{md(end - timedelta(days=1))}"
title = f"本週開賣總覽（{rng}）：" + ("、".join(names) if names else "近期開賣整理")
slug = f"weekly-sales-{start:%Y-%m-%d}"
srcs = []
for _, _, c in events:
    if c.get("sourceUrl") and c["sourceUrl"] not in [u for _, u in srcs]:
        srcs.append((f'{c["artist"].split(" ")[0]}——{c.get("source", "")}', c["sourceUrl"]))
src_html = "；".join(f'<a href="{E(u)}" target="_blank" rel="noopener">{E(n)}</a>' for n, u in srcs)

meta = {"title": title, "description": f"{rng} 台灣演唱會開賣與釋票時間整理：" + "、".join(names) + "。時間、票價、售票平台與搶票前檢查。",
        "date": f"{start:%Y-%m-%d}", "category": "開賣總覽",
        "summary": "TODO: 一句話摘要（列在專欄頁）", "draft": True}
body = f"""<p class="meta"><a href="../">專欄</a> › 本週開賣總覽</p>
<h1>{E(title)}</h1>
<p class="meta">{start:%Y/%m/%d} · 開賣總覽 · 資料截至 {UPDATED}</p>

<p class="lead">TODO: 導言 1–2 句，點出本週最重要的開賣（撞期、大型場館、需要先登記的優先購）。</p>

{chr(10).join(sections)}

<p>TODO: 本週提醒 1 段（例如撞期分工、優先購需先填問卷或驗證、實名制要備好的資料）。</p>

<h2>開賣前 10 分鐘檢查</h2>
<ul>
<li>售票平台帳號已登入，手機與 Email 驗證完成。</li>
<li>實名制場次的同行者姓名、證件資料先備好。</li>
<li>信用卡額度與簡訊驗證碼收得到。</li>
<li>只從官方頁面購票，私訊代搶、要求先匯款的一律不理（見<a href="../../anti-fraud/">防詐騙聲明</a>）。</li>
</ul>
<p>想要每次開賣前自動跳提醒，可以在首頁「我的追蹤」<a href="../../#subscribe">訂閱開賣日曆</a>，場次更新會自動同步到手機日曆。</p>

<p class="meta" style="margin-top:20px">資料來源：{src_html}。本文為公開資訊整理，本站非售票單位，開賣時間與票價以主辦及官方售票平台公告為準。</p>
"""
out = os.path.join(ROOT, "content", "articles", slug + ".html")
if os.path.exists(out):
    if '"draft": false' in open(out, encoding="utf-8").read():
        sys.exit(f"{out} 是已發布文章，不會覆蓋；請改用其他起日")
    if "--force" not in sys.argv:
        sys.exit(f"{out} 草稿已存在；要覆蓋請加 --force")
open(out, "w", encoding="utf-8").write("<!--" + json.dumps(meta, ensure_ascii=False, indent=1) + "-->\n" + body)

url = f"{SITE_URL}articles/{slug}/"
fb_lines = [f"・{c['artist']} {md(datetime.fromisoformat(c['showISO']))} {c['venue']}｜{kind} {t:%-m/%-d %H:%M}｜{c['platform']}"
            for t, kind, c in events]
tags = " ".join("#" + re.sub(r"\W", "", c["artist"].split(" ")[0]) for _, _, c in events[:5])
social = f"""# {title}｜社群草稿（請改寫後再發）

## FB
🎫 {rng} 開賣總覽
{chr(10).join(fb_lines) or "（區間內無開賣）"}
TODO: 一句本週重點提醒
完整時間表與官方連結 👉 {url}
※ 以官方公告為準，只在官方平台購票。

## IG／Threads
{rng} 開賣 🎫
{chr(10).join(f"{c['artist'].split(' ')[0]} {t:%-m/%-d %H:%M}（{c['platform']}）" for t, _, c in events)}
完整時間表在個人檔案連結
#演唱會 #搶票 {tags}
"""
open(os.path.join(ROOT, "content", "articles", slug + ".social.md"), "w", encoding="utf-8").write(social)

text = re.sub(r"\s", "", re.sub(r"<[^>]+>", "", body[body.index('<p class="lead">'):body.index('<p class="meta" style')]))
print(f"草稿：{out}\n社群：{out[:-5]}.social.md\n區間 {rng}，開賣／釋票 {len(events)} 筆，待公布 {len(pending)} 場，正文約 {len(text)} 字（目標 600–800）")
for w in warn:
    print("⚠", w)
