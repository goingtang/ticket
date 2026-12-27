#!/usr/bin/env python3
"""產生網站子頁面（使用手冊、專欄、條款、資料來源…）。

用法：python3 tools/gen_pages.py
演出資料與更新日期一律讀自 index.html 的 CONCERTS 與 UPDATED，改資料只要改 index.html 再重跑。
"""
import os, re, sys, html, json

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "演唱會搶票日曆提醒"
BASE = "https://t.letsfei.com/"

src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
UPDATED = re.search(r'var UPDATED = "([^"]+)"', src).group(1)
import subprocess
_js = re.search(r"var CONCERTS = (\[[\s\S]*?\n\]);", src).group(1)
_raw = json.loads(subprocess.run(["node", "-e", "process.stdout.write(JSON.stringify(" + _js + "))"],
                                 capture_output=True, text=True, check=True).stdout)
concerts = [{k: ("" if v is None else v) for k, v in c.items()} for c in _raw]
for c in concerts:
    for k in ["id", "artist", "title", "dateLabel", "showISO", "city", "venue", "saleLabel", "saleISO", "price", "minPrice",
              "platform", "url", "status", "note", "source", "sourceUrl", "statusLabel", "releaseISO", "releaseLabel"]:
        c.setdefault(k, "")

CSS = """:root{--bg:#0d1020;--bg2:#151936;--card:#1b2044;--card2:#23295a;--ink:#f5f3ff;--muted:#b9bce0;--line:#343a6e;--accent:#ff5a5f;--accent2:#ffb347;--violet:#8b7cff;--ok:#3ddc97;--warn:#ffd166;--radius:18px}
@media(prefers-color-scheme:light){:root{--bg:#f4f4fb;--bg2:#eceafd;--card:#fff;--card2:#f0efff;--ink:#191c3a;--muted:#5a5e85;--line:#d9d7f2}}
*{box-sizing:border-box}body{margin:0;font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",system-ui,sans-serif;background:var(--bg);color:var(--ink);line-height:1.8}
a{color:var(--violet)}
.wrap{max-width:860px;margin:0 auto;padding:0 18px}
.topbar{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 90%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.topbar .wrap{display:flex;align-items:center;gap:12px;min-height:58px;max-width:1100px}
.brand{font-weight:900;text-decoration:none;color:var(--ink);white-space:nowrap}.brand b{color:var(--accent)}
.topnav{margin-left:auto;display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}
.topnav a{color:var(--muted);text-decoration:none;font-weight:700;padding:8px 10px;border-radius:999px;white-space:nowrap}
.topnav a:hover,.topnav a[aria-current]{background:var(--card2);color:var(--ink)}
main{padding:34px 0 56px}
h1{font-size:clamp(1.7rem,4vw,2.4rem);line-height:1.3;margin:0 0 6px}
h2{font-size:1.35rem;margin:36px 0 10px;padding-top:6px;scroll-margin-top:72px}
h3{font-size:1.1rem;margin:22px 0 6px}
.meta{color:var(--muted);font-size:.92rem;margin:0 0 24px}
.lead{font-size:1.08rem;color:var(--muted)}
.box{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:16px 20px;margin:18px 0}
.box.warn{border-color:var(--warn);background:color-mix(in srgb,var(--warn) 10%,var(--card))}
.toc{background:var(--card2);border-radius:14px;padding:12px 20px}.toc ol{margin:6px 0;padding-left:20px}
.table-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:14px;background:var(--card)}
table{width:100%;border-collapse:collapse;font-size:.93rem}th,td{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{color:var(--muted);white-space:nowrap}
.cards{display:grid;gap:14px}
.post{display:block;background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:18px 20px;text-decoration:none;color:var(--ink)}
.post:hover{border-color:var(--accent2)}.post b{font-size:1.15rem}.post span{color:var(--muted);display:block;font-size:.93rem}
.btn{display:inline-block;background:var(--accent);color:#fff;text-decoration:none;font-weight:800;padding:10px 18px;border-radius:999px}
.badge{display:inline-block;font-size:.82rem;font-weight:800;padding:3px 10px;border-radius:999px;background:var(--card2);color:var(--ink);vertical-align:middle}
.badge.onsale{background:color-mix(in srgb,var(--ok) 25%,var(--card))}.badge.upcoming{background:color-mix(in srgb,var(--accent2) 30%,var(--card))}
.badge.soldout,.badge.partial{background:color-mix(in srgb,var(--accent) 25%,var(--card))}.badge.cancelled{background:var(--line)}
.actions{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}.btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line)}
.btn[aria-disabled="true"]{opacity:.55;pointer-events:none}
.kv th{width:7.5em}
footer{border-top:1px solid var(--line);padding:28px 0 40px;color:var(--muted);font-size:.9rem}
footer nav{display:flex;flex-wrap:wrap;gap:6px 16px;margin-bottom:10px}footer a{color:var(--muted)}
"""

NAV = [("首頁", ""), ("演唱會一覽", "concert/"), ("使用手冊", "guide/"), ("專欄", "articles/"), ("資料來源", "sources/")]
FOOT = [("首頁", ""), ("演唱會一覽", "concert/"), ("使用手冊", "guide/"), ("專欄", "articles/"), ("隱私權政策", "privacy/"),
        ("服務條款與著作權", "terms/"), ("著作權聲明", "terms/#ip"), ("免責聲明", "disclaimer/"),
        ("防詐騙聲明", "anti-fraud/"), ("資料來源與更新時間", "sources/")]


def page(path, title, desc, body, current=None, ld=None, og_type="website"):
    depth = path.count("/")
    up = "../" * depth
    nav = "".join('<a href="%s%s"%s>%s</a>' % (up, h, ' aria-current="page"' if h == current else "", t) for t, h in NAV)
    foot = "".join('<a href="%s%s">%s</a>' % (up, h, t) for t, h in FOOT)
    url = BASE + path
    crumbs = [{"@type": "ListItem", "position": 1, "name": "首頁", "item": BASE}]
    if path.startswith("articles/") and path != "articles/":
        crumbs.append({"@type": "ListItem", "position": 2, "name": "專欄", "item": BASE + "articles/"})
    if path.startswith("concert/") and path != "concert/":
        crumbs.append({"@type": "ListItem", "position": 2, "name": "演唱會一覽", "item": BASE + "concert/"})
    crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": title, "item": url})
    graph = [{"@type": "BreadcrumbList", "itemListElement": crumbs}] + (ld or [])
    ldjson = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    doc = f"""<!doctype html>
<html lang="zh-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{title}｜{SITE}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{title}｜{SITE}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:locale" content="zh_TW">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}assets/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{url}">
<script type="application/ld+json">{ldjson}</script>
<link rel="icon" type="image/png" sizes="32x32" href="{up}assets/icons/favicon-32.png">
<link rel="apple-touch-icon" href="{up}assets/icons/apple-touch-icon.png">
<link rel="manifest" href="{up}manifest.webmanifest">
<meta name="theme-color" content="#0d1020">
<link rel="stylesheet" href="{up}assets/pages.css">
</head>
<body>
<header class="topbar"><div class="wrap"><a class="brand" href="{up}">演唱會<b>搶票</b>日曆提醒</a><nav class="topnav" aria-label="主要導覽">{nav}</nav></div></header>
<main><div class="wrap">
{body.strip()}
</div></main>
<footer><div class="wrap"><nav aria-label="頁尾導覽">{foot}</nav>
<p>{SITE} · 資料更新 {UPDATED} · 本站為資訊整理服務，非售票單位；只連官方售票平台，嚴禁搶票機器人與黃牛媒合。</p></div></footer>
<script>if("serviceWorker" in navigator&&(location.protocol==="https:"||location.hostname==="localhost"))navigator.serviceWorker.register("/sw.js").catch(function(){{}});</script>
</body>
</html>
"""
    out = os.path.join(ROOT, path)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(doc)


# ---------------- 使用手冊 ----------------
page("guide/", "使用手冊", "演唱會搶票日曆提醒的完整操作說明：找場次、看懂售票狀態、追蹤藝人、下載 .ics 日曆提醒、預算試算與住宿規劃。", """
<h1>使用手冊</h1>
<p class="meta">最後更新：2026/12/27</p>
<p class="lead">這份手冊說明本站每個功能怎麼用。整個網站不需要註冊或登入，打開就能用；你的追蹤與設定只存在自己的瀏覽器裡。</p>
<div class="toc"><b>目錄</b><ol>
<li><a href="#find">找到想看的演唱會</a></li><li><a href="#status">看懂卡片與售票狀態</a></li>
<li><a href="#follow">追蹤藝人與 .ics 日曆提醒</a></li><li><a href="#calendar">月曆檢視</a></li>
<li><a href="#budget">預算試算與同行分攤</a></li><li><a href="#share">分享文字與分享圖卡</a></li>
<li><a href="#venue">場館交通與住宿</a></li><li><a href="#data">匯出與刪除你的資料</a></li><li><a href="#faq">常見問題</a></li></ol></div>

<h2 id="find">1. 找到想看的演唱會</h2>
<ul>
<li><b>搜尋列</b>：輸入藝人、場館或城市，例如「IU」「高雄巨蛋」「台北」。</li>
<li><b>篩選</b>：可依城市、售票狀態、月份與排序（開賣時間／演出日期／最低票價）縮小範圍。月份會依資料自動列出，選某個月份時，當月有<b>開賣、釋票或演出</b>的場次都會顯示。</li>
<li><b>快速按鈕</b>：「即將開賣」「已開賣可購票」「我追蹤的」「本週開賣」一鍵切換。</li>
<li><b>本週開賣列</b>：首頁上方列出未來 7 天內的開賣與釋票時間，點一下直接跳到該場詳情。</li>
<li><b>首頁倒數</b>：顯示下一個全面開賣（或公告釋票）的場次，倒數到秒。</li>
</ul>

<h2 id="status">2. 看懂卡片與售票狀態</h2>
<div class="table-wrap"><table><thead><tr><th>標籤</th><th>意思</th><th>主要按鈕</th></tr></thead><tbody>
<tr><td>即將開賣</td><td>已公布開賣時間，尚未開始販售。卡片會顯示倒數。</td><td>查看售票詳情（官方頁）</td></tr>
<tr><td>已開賣</td><td>開賣時間已過。是否還有票以官方頁庫存為準。</td><td>前往購票（官方頁）</td></tr>
<tr><td>完售／待釋票</td><td>依官方或媒體資訊已售完；有公布釋票時間會另外倒數。</td><td>查看官方釋票</td></tr>
<tr><td>尚未公布</td><td>演出已宣布，但售票時間或平台未公布。</td><td>售票詳情待公布（無連結）</td></tr>
<tr><td>已取消</td><td>主辦或售票平台公告取消。</td><td>查看官方取消／退票公告</td></tr>
</tbody></table></div>
<p>紅色小標籤會提示異動，例如「已加場」「延期／改期」「售票待確認」。每張卡片的「詳情／分享」裡都有<b>資料來源連結</b>，可以回原始公告核對。</p>
<p class="box">「已開賣／即將開賣」是依你裝置的時間自動判斷，所以開賣那一刻卡片會自己切換狀態，不用重新整理。若資料超過 7 天未更新，頁面最上方會出現黃色提醒，此時請特別以官方頁為準。</p>

<h2 id="follow">3. 追蹤藝人與 .ics 日曆提醒</h2>
<ol>
<li>在卡片按「<b>追蹤藝人</b>」，按鈕變成「已追蹤」。</li>
<li>到「<b>我的追蹤</b>」頁，選擇提醒時機：前 1 天、前 1 小時、前 10 分鐘、開賣當下（可複選）。</li>
<li>按「<b>下載 .ics 日曆提醒</b>」，打開下載的檔案，加入手機或電腦的日曆。</li>
</ol>
<p>之後日曆 App 會在你選的時間跳出提醒，提醒內容附有官方售票連結。若該場有公布釋票時間，會另外產生一筆「釋票提醒」。</p>
<ul>
<li><b>單場提醒</b>：在任一場次的「詳情／分享」按「加入日曆提醒」，只下載那一場。</li>
<li><b>異動檢查提醒</b>：開啟後，完售、部分售完、尚未公布或有加場的追蹤場次，會在下載時多一筆「隔天中午回官方頁檢查」的提醒。這只是提醒你去看，不代表一定會釋票。</li>
</ul>
<p class="box warn">提醒是存在<b>你的日曆</b>裡，之後若開賣時間異動，舊的提醒不會自動更新。請在開賣前回本站或官方頁確認，必要時重新下載 .ics。</p>

<h3 id="subscribe">推薦：訂閱開賣日曆（自動更新）</h3>
<p>下載的 .ics 是「一次性」的，之後資料異動不會跟著改。如果想要日曆<b>自動同步</b>本站資料，可以在「我的追蹤」頁按「<b>訂閱開賣日曆</b>」：</p>
<ul>
<li><b>iPhone／Mac</b>：按「訂閱（Apple 行事曆）」，確認後即可。iPhone 預設可能會「移除提醒」，若要跳提醒，請在訂閱設定中關閉「移除提醒」，或到「設定 → 行事曆 → 帳號 → 已訂閱的行事曆」調整。</li>
<li><b>Google 日曆／Android</b>：按「訂閱（Google 日曆）」，用電腦或手機瀏覽器登入 Google 後按「新增」。Google 日曆不會套用訂閱檔內的提醒，可在該日曆的設定裡自行加上「預設通知」。</li>
<li><b>Outlook 或其他日曆</b>：按「複製訂閱網址」，在日曆 App 選「從網址訂閱／加入網際網路行事曆」貼上。</li>
</ul>
<p>訂閱日曆收錄本站<b>所有</b>已公布開賣時間的場次（含釋票），不限於你追蹤的場次；日曆 App 通常每幾小時到一天同步一次，開賣前仍建議回官方頁確認。</p>

<h3 id="install">加到手機主畫面（像 App 一樣使用）</h3>
<ul>
<li><b>iPhone／iPad</b>：用 Safari 開啟本站 → 點下方「分享」按鈕 → 選「加入主畫面」。</li>
<li><b>Android</b>：用 Chrome 開啟，在「我的追蹤」頁按「加到主畫面」，或從瀏覽器選單選「安裝應用程式」。</li>
<li><b>電腦</b>：Chrome／Edge 網址列右側的「安裝」圖示。</li>
</ul>
<p>加到主畫面後會以全螢幕開啟，離線時也能看最近瀏覽過的頁面；不過開賣時間可能異動，<b>開賣前請連網重新整理</b>，並以官方售票頁為準。你的追蹤與提醒設定仍只存在這台裝置。</p>

<h2 id="calendar">4. 月曆檢視</h2>
<p>「月曆」頁從本月起，把資料中所有開賣、釋票與演出日畫成月曆：<b>橘色是開賣／釋票日，紫色是演出日</b>。點任一事件會跳回首頁並打開該場詳情。已取消的場次不會出現在月曆上。</p>

<h2 id="budget">5. 預算試算與同行分攤</h2>
<p>在「我的追蹤」頁右側，選擇場次會自動帶入該場<b>最低票價</b>，再填張數、手續費、交通、住宿晚數與餐飲周邊，就會算出預估總額。下方填同行人數，會算出每人約略分攤金額；集合時間與地點也會一起存起來，並放進分享文字。</p>
<p>預設數字只是範例，請依你實際的票種與行程修改。手續費以各售票平台當場顯示為準。</p>

<h2 id="share">6. 分享文字與分享圖卡</h2>
<p>每場的「詳情／分享」可以：</p>
<ul><li><b>複製分享文字</b>：藝人、演出日、場館、售票時間與倒數，方便貼到群組。</li>
<li><b>下載分享圖卡 PNG</b>：1200×630 的圖片，適合社群貼文。</li></ul>

<h2 id="venue">7. 場館交通與住宿</h2>
<p>「場館住宿」頁整理台北大巨蛋、台北小巨蛋、高雄巨蛋、高雄世運主場館、林口體育館、臺北流行音樂中心的座位概況、交通、散場分流與周邊住宿區域。實際座位圖與視線遮蔽區，請以該場官方售票頁為準。</p>
<p>頁面下方有 Trip.com 酒店連結，依城市分類。這些是<b>聯盟連結</b>，透過連結訂房本站可能獲得分潤，不影響你的價格，詳見<a href="../privacy/#affiliate">聯盟揭露</a>。</p>

<h2 id="data">8. 匯出與刪除你的資料</h2>
<ul><li><b>匯出我的資料</b>：下載一個 JSON 檔，內含追蹤清單、提醒設定、檢查清單、預算與集合資訊。</li>
<li><b>刪除本機資料</b>：清除本站存在這個瀏覽器的所有資料，回到初始狀態。</li></ul>
<p>因為資料只存在本機，<b>換手機、換瀏覽器或清除瀏覽紀錄後，追蹤清單不會跟著過去</b>。</p>

<h2 id="faq">9. 常見問題</h2>
<h3>iPhone 怎麼加入 .ics？</h3>
<p>用 Safari 下載後，點下載的檔案，選「加入全部」即可加到「行事曆」App。</p>
<h3>Android 怎麼加入 .ics？</h3>
<p>下載後從通知列或「檔案」App 打開，選擇日曆 App 匯入。若手機無法直接開啟，可在電腦版 Google 日曆的「設定 → 匯入與匯出」匯入這個檔案。</p>
<h3>為什麼有些場次沒有購票按鈕？</h3>
<p>售票平台或連結尚未公布時，本站不放猜測的連結，按鈕會顯示「售票詳情待公布」。</p>
<h3>發現資料錯誤怎麼辦？</h3>
<p>請依<a href="../sources/#report">資料來源與更新時間</a>頁的方式回報，並附上官方公告連結。</p>
<h3>本站會幫忙搶票或轉讓票券嗎？</h3>
<p>不會。本站不販售、不代購、不媒合轉讓，詳見<a href="../anti-fraud/">防詐騙聲明</a>。</p>
""", current="guide/")

# ---------------- 專欄文章 ----------------
n = len(concerts)
# 專欄文章寫於 2026/12/15，數字固定為當時資料，不隨資料更新變動
a_n, a_up, a_sold, a_tba = 24, 3, 3, 2
article = f"""
<p class="meta"><a href="../">專欄</a> · 2026/12/15 · 文中場次資料截至 2026/12/15</p>
<h1>搶票只差一分鐘？我把台灣演唱會開賣時間整理成一個提醒工具</h1>
<p class="lead">開賣時間散在各家官網和社群，等你想起來，票已經沒了。這個工具把開賣時間、倒數和官方連結整理在同一頁，還能加進手機日曆提醒你。</p>

<h2>為什麼需要一個「開賣提醒」？</h2>
<p>熱門演唱會的門票，常常在開賣後很短的時間內就賣完。像 TXT 高雄巨蛋場，媒體報導開賣約 20 分鐘就完售（NOWnews 報導，拓元售票開賣日 2026/12/13）。很多人不是搶輸，而是根本沒注意到開賣時間。</p>
<p>開賣資訊是公開的，只是太分散：五家售票平台各有頁面，主辦又分會員預售、抽選、一般販售好幾個階段，就像重要消息夾在五份報紙的不同版面裡。</p>

<h2>這個工具能幫你做什麼</h2>
<p><b>第一，集中看開賣時間。</b>截至 2026/12/15 收錄 {a_n} 場近期在台演出，其中 {a_up} 場即將開賣、{a_sold} 場已完售或待釋票、{a_tba} 場售票時間尚未公布。每張卡片寫清楚開賣階段、票價與平台，並附資料來源。</p>
<p><b>第二，倒數加日曆提醒。</b>按「追蹤藝人」，再選提醒時機（前 1 天、前 1 小時、前 10 分鐘或開賣當下），下載 .ics 檔加入手機日曆。時間到日曆就會跳提醒，裡面附官方購票連結。</p>
<p><b>第三，只連官方平台。</b>「已開賣」的場次顯示「前往購票」，「即將開賣」的場次先帶你看售票詳情，全部都連到官方售票頁。本站不賣票、不代購，也不媒合轉讓。</p>
<p><b>第四，跨縣市行程一起規劃。</b>整理六個常見場館的交通、散場分流與周邊住宿，還有預算試算：票價、手續費、交通、住宿加起來要花多少、幾個人分攤，一次算好。</p>

<h2>建議的搶票順序</h2>
<ol>
<li>先追蹤想看的場次，下載日曆提醒。</li>
<li>開賣前一天完成售票平台會員註冊與手機驗證，實名制場次先備好同行者資料。</li>
<li>跨縣市的話，先訂<b>可免費取消</b>的住宿，搶到票再決定交通。</li>
<li>開賣時只用一個視窗操作，不要重複重新整理。</li>
<li>沒搶到也別急著找黃牛，回官方頁留意釋票與加場。</li>
</ol>

<h2>你的資料留在自己手機</h2>
<p>工具不用註冊，不收集姓名、電話或付款資料，追蹤與設定只存在你的瀏覽器，可隨時匯出或刪除。</p>

<h2>小提醒</h2>
<p>售票資訊可能臨時異動，例如 Maroon 5 高雄場已由拓元在 2026/12/14 公告取消。一切以官方公告為準。任何要你先匯款、加 LINE 私下交易的「代搶」「轉讓」都請提高警覺，詳見<a href="../../anti-fraud/">防詐騙聲明</a>。</p>

<p><a class="btn" href="../../">打開演唱會搶票日曆提醒</a></p>
<p class="meta" style="margin-top:20px">資料來源：各場次之主辦單位公告與官方售票平台頁面（拓元售票、寬宏售票、Ticket Plus 遠大售票、KKTIX、ibon 售票），以及 NOWnews 等媒體報導；完整清單見<a href="../../sources/">資料來源與更新時間</a>。本文僅為工具介紹與資訊整理，售票資訊以官方公告為準。</p>
"""
page("articles/concert-ticket-reminder/", "搶票只差一分鐘？我把台灣演唱會開賣時間整理成一個提醒工具",
     "介紹演唱會搶票日曆提醒：集中查看台灣演唱會開賣時間、倒數、.ics 日曆提醒、官方購票連結與跨縣市住宿規劃。", article, current="articles/",
     og_type="article",
     ld=[{"@type": "Article", "headline": "搶票只差一分鐘？我把台灣演唱會開賣時間整理成一個提醒工具",
          "description": "介紹演唱會搶票日曆提醒：集中查看台灣演唱會開賣時間、倒數、.ics 日曆提醒、官方購票連結與跨縣市住宿規劃。",
          "datePublished": "2026-12-15", "dateModified": "2026-12-27", "inLanguage": "zh-TW",
          "image": BASE + "assets/og.jpg", "mainEntityOfPage": BASE + "articles/concert-ticket-reminder/",
          "author": {"@type": "Organization", "name": SITE, "url": BASE},
          "publisher": {"@type": "Organization", "name": SITE, "url": BASE}}])


weekly = """
<p class="meta"><a href="../">專欄</a> › 本週開賣總覽</p>
<h1>本週開賣總覽（12/27～1/16）：太妍、5566 今天中午開搶，徐佳瑩、頑童 1 月接力</h1>
<p class="meta">2026/12/27 · 開賣總覽 · 資料截至 2026/12/27 上午</p>

<p class="lead">今天中午 12 點有兩檔同時開賣，接著 1 月還有徐佳瑩與頑童的優先購。以下依時間排好，附上每場的官方售票連結與要先準備的事。</p>

<h2>今天 12/27（日）12:00：兩檔同時開賣</h2>
<p><b><a href="../../concert/taeyeon-taipei/">太妍 TAEYEON《F.L.Y.》</a></b>：2027/4/3（六）18:00 台北大巨蛋，拓元全面開賣，票價 NT$3,880–6,680。每人每場限購 4 張；主辦提醒特B1、特B2 區有部分視線遮蔽，選位前先看座位圖。</p>
<p><b><a href="../../concert/5566-taipei/">5566《NEVER DIE 永不落幕》</a></b>：2027/2/20（六）17:56 台北小巨蛋，KKTIX 與全家 FamiPort 同步開賣，票價 NT$756–5,566，每筆訂單限購 4 張。KKTIX 要先完成手機與 Email 驗證；FamiPort 由系統配位、限付現金。</p>
<p>兩檔撞在同一分鐘、又在不同平台，如果兩場都想去，建議和朋友分工，一人負責一個平台。</p>

<h2>1/4～1/9：徐佳瑩開賣、頑童先填問卷</h2>
<p><b><a href="../../concert/lala-taipei/">徐佳瑩「人為什麼要唱歌」</a></b>：2027/4/24–25 台北小巨蛋。台新卡友 1/8（五）18:00 優先購，1/9（六）ibon 一般開賣，確切時間與票價還沒公布，公布後本站會補上倒數。</p>
<p>想搶頑童本色會員優先購的人，要在 <b>1/4～1/8</b> 到本色官網填寫優先購票確認問卷，沒填就排不進優先購。</p>

<h2>1/15～1/16：頑童 MJ116 首登大巨蛋</h2>
<p><b><a href="../../concert/mj116-taipei/">頑童 MJ116 OGS 大巨蛋演唱會</a></b>：2027/3/20–21。台新 Richart 卡友 1/15（五）12:00–18:00 優先購，本色會員 1/16（六）11:00 與 13:30 分兩梯。票價、實名制與一般開賣時間都還沒公布。</p>

<h2>開賣前 10 分鐘檢查</h2>
<ul>
<li>售票平台帳號已登入，手機與 Email 驗證完成。</li>
<li>實名制場次的同行者姓名、證件資料先備好。</li>
<li>信用卡額度與簡訊驗證碼收得到。</li>
<li>只從官方頁面購票，私訊代搶、要求先匯款的一律不理（見<a href="../../anti-fraud/">防詐騙聲明</a>）。</li>
</ul>
<p>想要每次開賣前自動跳提醒，可以在首頁「我的追蹤」<a href="../../#subscribe">訂閱開賣日曆</a>，之後場次更新會自動同步到手機日曆。</p>

<p class="meta" style="margin-top:20px">資料來源：太妍——遠雄創藝公告（<a href="https://news.tvbs.com.tw/entertainment/jk-pop/4052922" target="_blank" rel="noopener">TVBS 整理</a>）；5566——<a href="https://www.nownews.com/news/6903497" target="_blank" rel="noopener">NOWnews 2026/12/27</a>；徐佳瑩——<a href="https://n.yam.com/Article/20261221153052" target="_blank" rel="noopener">品傳媒（蕃新聞轉載）2026/12/21</a>、<a href="https://life.tw/entertainment/concerts" target="_blank" rel="noopener">LIFE 生活網</a>；頑童——<a href="https://ctinews.com/news/items/pRnYPRlExY" target="_blank" rel="noopener">中天新聞網 2026/12/16</a>。本文為公開資訊整理，本站非售票單位，開賣時間與票價以主辦及官方售票平台公告為準。</p>
"""
page("articles/weekly-sales-2026-12-27/", "本週開賣總覽（12/27～1/16）：太妍、5566 今天開搶，徐佳瑩、頑童 1 月接力",
     "12/27 中午太妍大巨蛋、5566 小巨蛋同時開賣；1/8 徐佳瑩台新卡友優先購、1/9 ibon 開賣；1/15 頑童 MJ116 大巨蛋優先購。整理時間、票價、平台與搶票前檢查。",
     weekly, current="articles/", og_type="article",
     ld=[{"@type": "Article", "headline": "本週開賣總覽（12/27～1/16）：太妍、5566 今天開搶，徐佳瑩、頑童 1 月接力",
          "datePublished": "2026-12-27", "dateModified": "2026-12-27", "inLanguage": "zh-TW",
          "image": BASE + "assets/og.jpg", "mainEntityOfPage": BASE + "articles/weekly-sales-2026-12-27/",
          "author": {"@type": "Organization", "name": SITE, "url": BASE},
          "publisher": {"@type": "Organization", "name": SITE, "url": BASE}}])

page("articles/", "專欄", "演唱會搶票日曆提醒專欄：工具介紹、搶票準備、場館與跨縣市行程攻略。", """
<h1>專欄</h1>
<p class="lead">工具介紹、搶票準備與看演唱會的實用整理。</p>
<div class="cards">
<a class="post" href="weekly-sales-2026-12-27/"><b>本週開賣總覽（12/27～1/16）：太妍、5566 今天開搶，徐佳瑩、頑童 1 月接力</b><span>2026/12/27 · 開賣總覽</span><span>今天中午兩檔同時開賣，1 月徐佳瑩、頑童優先購接力，時間、票價、平台一次排好。</span></a>
<a class="post" href="concert-ticket-reminder/"><b>搶票只差一分鐘？我把台灣演唱會開賣時間整理成一個提醒工具</b><span>2026/12/15 · 工具介紹</span><span>開賣時間散在各家平台，這個工具把倒數、日曆提醒和官方連結整理在同一頁。</span></a>
</div>
""", current="articles/")

# ---------------- 隱私權政策 ----------------
page("privacy/", "隱私權政策", "演唱會搶票日曆提醒的隱私權政策：本站不需註冊，個人設定只存於你的瀏覽器 localStorage。", """
<h1>隱私權政策</h1>
<p class="meta">生效日期：2026/12/15</p>
<p>本政策說明「演唱會搶票日曆提醒」（以下稱「本站」）如何處理你的資料。使用本站即表示你已閱讀並了解本政策。</p>

<h2 id="collect">一、本站不蒐集的資料</h2>
<p>本站不需註冊或登入，<b>不蒐集你的姓名、電話、身分證字號、地址或任何付款資料</b>，也不提供購票或付款功能。</p>

<h2 id="local">二、存在你裝置上的資料（localStorage）</h2>
<p>以下資料只存在你所用瀏覽器的 localStorage，<b>不會傳送到本站伺服器</b>：</p>
<ul><li>追蹤的場次清單</li><li>提醒時機設定與「異動檢查提醒」開關</li><li>搶票前檢查清單的勾選狀態</li><li>預算試算數字、同行人數、集合時間與地點</li><li>Email 推播候補（目前僅存本機，尚未正式訂閱，本站不會寄信）</li></ul>
<p>你可以隨時在「我的追蹤」頁使用「匯出我的資料」下載，或用「刪除本機資料」「刪除候補」清除；清除瀏覽器網站資料也會一併刪除。</p>
<p>下載的 .ics 日曆檔與分享圖卡是在你的瀏覽器內產生，存到你的裝置或日曆後，由你自行管理。</p>

<h2 id="analytics">三、流量分析</h2>
<p>本站程式保留 Google Analytics 4（GA4）的設定欄位，<b>目前未啟用</b>。若日後啟用，將用於了解功能使用情形（例如頁面切換、搜尋篩選、追蹤、下載提醒、點擊售票或住宿連結等事件），不會傳送你輸入的 Email、集合地點等內容，並會在本頁更新說明。GA4 的資料處理依 Google 隱私權政策。</p>

<h2 id="hosting">四、網站代管</h2>
<p>本站透過 GitHub Pages 代管。為維持服務與安全，GitHub 可能記錄造訪者的 IP 位址等技術資訊，相關處理依 GitHub 隱私權聲明。</p>

<h2 id="affiliate">五、外部連結與聯盟揭露</h2>
<p>本站連結至各官方售票平台與 Trip.com 等外部網站。你點擊離開本站後，該網站如何蒐集與使用資料，依各該網站的隱私權政策處理。</p>
<p>本站住宿版位為 Trip.com 酒店<b>聯盟連結</b>（頁面標示「聯盟連結」）。透過這些連結訂房，Trip.com 可能使用 Cookie 或網址參數記錄來源，本站可能因此獲得分潤；你支付的價格與直接訂房相同，是否訂房完全由你決定。</p>

<h2 id="children">六、未成年人</h2>
<p>本站未針對未成年人蒐集任何資料。未成年人購票請依各售票平台規定，並在法定代理人同意下進行。</p>

<h2 id="change">七、政策修訂</h2>
<p>本政策如有修訂，會更新本頁並修改上方生效日期。</p>

<h2 id="contact">八、聯絡方式</h2>
<p>對本政策有疑問，請透過本站 <a href="https://github.com/goingtang/ticket/issues" rel="noopener">GitHub Issues</a> 留言。請勿在公開留言中填寫個人資料。</p>
""")

# ---------------- 服務條款與著作權 ----------------
page("terms/", "服務條款與著作權", "演唱會搶票日曆提醒的服務條款、使用規範與著作權聲明。", """
<h1>服務條款與著作權</h1>
<p class="meta">生效日期：2026/12/15</p>
<p>歡迎使用「演唱會搶票日曆提醒」（以下稱「本站」）。使用本站即表示你同意以下條款；若不同意，請停止使用。</p>

<h2 id="service">一、服務內容</h2>
<p>本站提供台灣演唱會售票資訊整理、開賣倒數、.ics 日曆提醒、預算試算、場館交通與住宿資訊。本站<b>不是主辦單位，也不是售票單位</b>，不販售、代購、保留或轉讓任何票券。</p>

<h2 id="info">二、資訊性質</h2>
<p>本站資料整理自主辦單位、官方售票平台與公開報導，並標示來源與更新時間。演出日期、票價、售票階段、座位與退換票規定，<b>一律以主辦單位與官方售票平台公告為準</b>。詳見<a href="../disclaimer/">免責聲明</a>與<a href="../sources/">資料來源與更新時間</a>。</p>

<h2 id="rules">三、使用規範</h2>
<p>使用本站時，你同意不從事下列行為：</p>
<ul><li>使用自動化程式大量擷取本站內容，或干擾本站正常運作。</li>
<li>將本站用於搶票機器人、黃牛轉售、票券加價媒合等行為。</li>
<li>以本站名義或冒用本站外觀進行販售、收款、詐騙或其他違法行為。</li>
<li>違反中華民國法令或侵害他人權利的其他行為。</li></ul>
<p>依《文化創意產業發展法》第 10 條之 1，以不正方法（例如使用電腦程式）取得藝文表演票券，或以超過票面金額、定價販售，可能涉及刑事責任或高額罰鍰，請勿以身試法。</p>

<h2 id="links">四、外部連結</h2>
<p>本站連往的售票平台、住宿平台與新聞網站由第三方經營，其內容、交易與服務由該第三方負責。住宿連結含聯盟連結，說明見<a href="../privacy/#affiliate">隱私權政策</a>。</p>

<h2 id="ip">五、著作權聲明</h2>
<p>本站的版面設計、程式碼、文字整理、使用手冊、專欄文章、插圖與分享圖卡樣式，著作權屬本站所有，受中華民國著作權法保護。</p>
<ul>
<li><b>歡迎分享</b>：個人以非商業目的分享本站網址、單一場次的分享文字或分享圖卡，無須事先同意。</li>
<li><b>引用專欄</b>：可在合理範圍內引用部分內容，請註明出處「演唱會搶票日曆提醒」並附上原文連結。</li>
<li><b>禁止行為</b>：未經書面同意，不得整頁轉載、大量複製資料表、重製網站，或將本站內容用於商業用途。</li>
</ul>
<p>藝人名稱、演出名稱、售票平台名稱與商標屬各權利人所有，本站僅為辨識與資訊整理目的引用，不代表與其有合作或授權關係。演出資訊本身（日期、場館、票價等事實）來自原始公告，原始公告的著作權屬各發布者。</p>
<p>若你認為本站內容侵害你的權利，請透過 <a href="https://github.com/goingtang/ticket/issues" rel="noopener">GitHub Issues</a> 說明權利內容與相關連結，本站確認後將盡速處理。</p>

<h2 id="change">六、服務變更與終止</h2>
<p>本站可能隨時調整、暫停或終止部分或全部服務，並更新本條款。條款修訂後繼續使用本站，視為同意修訂內容。</p>

<h2 id="law">七、準據法</h2>
<p>本條款以中華民國法律為準據法。</p>
""")

# ---------------- 免責聲明 ----------------
page("disclaimer/", "免責聲明", "演唱會搶票日曆提醒的免責聲明：售票資訊以官方公告為準，本站不保證購票結果。", """
<h1>免責聲明</h1>
<p class="meta">生效日期：2026/12/15</p>

<h2>一、資訊僅供參考</h2>
<p>本站整理的演出日期、開賣時間、票價、售票平台、實名制規定、場館交通與住宿資訊，均來自主辦單位、官方售票平台與公開報導，<b>僅供參考</b>。售票資訊可能隨時異動（例如加場、改期、取消、釋票、票價調整），本站雖盡力更新，但無法保證即時、完整與正確。<b>一切以主辦單位與官方售票平台當下公告為準。</b></p>

<h2>二、不保證購票結果</h2>
<p>本站不是售票單位，不保證你能買到票。因開賣時間異動、平台系統狀況、庫存、網路或裝置問題造成未能購票或購票結果不如預期，本站不負賠償責任。</p>

<h2>三、日曆提醒</h2>
<p>.ics 日曆提醒是依下載當下的資料產生，存進你的日曆後<b>不會自動更新</b>。提醒能否準時跳出，取決於你的裝置、日曆 App 與通知設定。請在開賣前回官方頁再次確認時間。</p>

<h2>四、預算試算</h2>
<p>預算試算與分攤金額為依你輸入數字計算的估算值，實際票價、手續費、交通與住宿費用以各平台結帳金額為準。</p>

<h2>五、場館與交通資訊</h2>
<p>座位視野、散場分流、接駁與周邊住宿建議為一般性整理，實際座位圖、遮蔽區、加開班次與交通管制，以官方售票頁、場館與交通單位公告為準。</p>

<h2>六、外部網站</h2>
<p>本站連結的售票平台、Trip.com 與新聞網站由第三方經營。你與第三方之間的交易、退款、糾紛與資料處理，由該第三方依其條款負責，本站不介入也不負擔責任。</p>

<h2>七、非購買建議</h2>
<p>本站內容不構成任何購買建議。是否購票、購買哪個票區、是否訂房，請自行評估。</p>
""")

# ---------------- 防詐騙聲明 ----------------
page("anti-fraud/", "防詐騙聲明", "演唱會搶票日曆提醒防詐騙聲明：本站不賣票、不代購、不收款，教你辨識演唱會票券詐騙。", """
<h1>防詐騙聲明</h1>
<p class="meta">生效日期：2026/12/15</p>
<div class="box warn"><b>本站不賣票、不代購、不代搶、不媒合轉讓，也不會向你收取任何費用。</b><br>
本站不會主動私訊你、不會要求你加 LINE、不會要你匯款或提供信用卡號、驗證碼（OTP）或售票平台帳號密碼。任何自稱本站人員這樣做的，都是詐騙。</div>

<h2>一、常見演唱會票券詐騙手法</h2>
<ul>
<li><b>假轉讓</b>：在社群或拍賣平台低價或原價「讓票」，要求先匯款或轉帳，收款後失聯。</li>
<li><b>代搶票</b>：宣稱有「程式」「內部管道」可保證搶到票，先收訂金或手續費。</li>
<li><b>假售票網站</b>：仿冒官方售票平台頁面，引導你輸入信用卡資料或帳號密碼。</li>
<li><b>假客服</b>：以「訂單錯誤」「重複扣款」為由，要求你操作 ATM 或網銀「解除設定」。</li>
<li><b>要驗證碼</b>：以各種理由要你提供手機收到的 OTP 或登入驗證碼，盜用你的帳號。</li>
<li><b>實名制票轉賣</b>：實名制票券多數不得轉讓，入場須核對證件，買了也可能無法入場。</li>
</ul>

<h2>二、保護自己的方法</h2>
<ol>
<li>只從<b>官方售票平台</b>購票。本站每場的購票按鈕都直接連到官方頁，也可自行從主辦公告找連結。</li>
<li>購票前看網址是否為官方網域，不要點陌生簡訊或私訊裡的連結。</li>
<li>OTP 驗證碼、帳號密碼不給任何人，包括自稱客服的人。</li>
<li>官方客服不會要你操作 ATM 或網銀「解除分期」「取消設定」。</li>
<li>完售後等<b>官方釋票或加場</b>，不要找來路不明的轉售。</li>
</ol>

<h2>三、法律提醒</h2>
<p>依《文化創意產業發展法》第 10 條之 1，以超過票面金額或定價販售藝文表演票券，或以虛偽資料、電腦程式等不正方法購買票券，可能面臨罰鍰或刑事責任。不要買黃牛票，也不要當黃牛。</p>

<h2>四、遇到可疑狀況</h2>
<ul>
<li>撥打 <b>165 反詐騙諮詢專線</b>，或 110 報案。</li>
<li>立即聯絡你的發卡銀行，必要時停卡。</li>
<li>聯絡該售票平台的官方客服（從官網查詢聯絡方式，不要用對方提供的電話）。</li>
</ul>

<h2>五、冒用本站</h2>
<p>若發現有人冒用本站名稱或頁面進行販售、收款，請透過 <a href="https://github.com/goingtang/ticket/issues" rel="noopener">GitHub Issues</a> 告知，並優先向 165 或警方報案。本站對冒用者的行為不負任何責任。</p>
""")

# ---------------- 資料來源與更新時間 ----------------
STATUS = {"upcoming": "即將開賣", "onsale": "已開賣", "soldout": "完售／待釋票", "tba": "尚未公布", "cancelled": "已取消", "partial": "部分售完"}
rows = []
for c in concerts:
    srclink = f'<a href="{html.escape(c["sourceUrl"])}" target="_blank" rel="noopener">{html.escape(c["source"])}</a>' if c["sourceUrl"] else html.escape(c["source"])
    rows.append(f'<tr><td><a href="../concert/{c["id"]}/">{html.escape(c["artist"])}</a></td><td>{html.escape(c["city"])}・{html.escape(c["venue"])}</td><td>{html.escape(c["platform"])}</td><td>{STATUS.get(c["status"], c["status"])}</td><td>{srclink}</td></tr>')
page("sources/", "資料來源與更新時間", "演唱會搶票日曆提醒的資料來源、更新時間、整理原則與錯誤回報方式。", f"""
<h1>資料來源與更新時間</h1>
<p class="meta">資料最後更新：<b>{UPDATED}</b>（台灣時間）· 收錄 {n} 場</p>

<h2 id="principle">一、整理原則</h2>
<ul>
<li><b>官方優先</b>：以主辦單位公告與官方售票平台活動頁為第一來源；官方頁尚未上線時，才參考主辦轉述或媒體報導，並在卡片上標示來源。</li>
<li><b>查不到就不寫</b>：票價、開演時間、售票平台若未公布，一律標示「尚未公布／待確認」，不推估、不填補。</li>
<li><b>只連官方</b>：購票按鈕只連官方售票平台；平台尚未公布時不放連結。</li>
<li><b>狀態判斷</b>：「即將開賣／已開賣」依開賣時間與你裝置的時間自動切換；「完售」「取消」依官方公告或媒體報導人工標記。</li>
</ul>

<h2 id="types">二、資料來源類型</h2>
<div class="table-wrap"><table><thead><tr><th>類型</th><th>內容</th></tr></thead><tbody>
<tr><td>官方售票平台</td><td>拓元售票、寬宏售票、Ticket Plus 遠大售票、KKTIX、ibon 售票的活動頁與公告</td></tr>
<tr><td>主辦與場館</td><td>主辦單位（如 Live Nation Taiwan）公告、場館（如台北小巨蛋）最新消息</td></tr>
<tr><td>媒體報導</td><td>官方頁尚未提供完整資訊時，參考新聞報導並標示來源</td></tr>
</tbody></table></div>

<h2 id="update">三、更新時間</h2>
<p>網站頁首、頁尾與每場詳情都會標示資料更新日期。目前為人工更新，主要在<b>新演出公告、開賣、完售、加場、釋票、取消</b>等時點更新。兩次更新之間的異動，可能尚未反映在本站，請以官方頁為準。</p>

<h2 id="list">四、各場次資料來源</h2>
<div class="table-wrap"><table><thead><tr><th>藝人</th><th>城市・場館</th><th>售票平台</th><th>狀態（{UPDATED}）</th><th>資料來源</th></tr></thead><tbody>
{''.join(rows)}
</tbody></table></div>

<h2 id="report">五、錯誤回報</h2>
<p>發現日期、票價、狀態或連結有誤，請到 <a href="https://github.com/goingtang/ticket/issues" rel="noopener">GitHub Issues</a> 留言，或使用首頁「攻略」頁下方的「複製回報文字」，並附上：</p>
<ol><li>場次（藝人與城市）</li><li>錯誤的欄位與正確內容</li><li>官方公告連結</li></ol>
<p>本站核對官方公告後更新，並修改更新日期。</p>
""", current="sources/")

# ---------- 單場獨立頁 concert/<id>/ 與 演唱會一覽 concert/ ----------
from datetime import datetime, timezone

E = html.escape
NOW = datetime.now(timezone.utc)
WEEK = "一二三四五六日"


def parse_iso(v):
    return datetime.fromisoformat(v) if v else None


def status_info(c):
    """與首頁 statusInfo() 相同邏輯，於產生頁面當下判斷。"""
    if c["status"] == "cancelled":
        return "cancelled", "已取消"
    if c["status"] == "soldout":
        return "soldout", c["statusLabel"] or "完售／待釋票"
    if c["status"] == "partial":
        return "partial", "部分售完／待釋票"
    if c["status"] == "tba" or not c["saleISO"]:
        return "tba", "尚未公布"
    if parse_iso(c["saleISO"]) > NOW:
        return "upcoming", "即將開賣"
    return "onsale", "已開賣"


AVAIL = {"onsale": "InStock", "partial": "LimitedAvailability", "soldout": "SoldOut", "upcoming": "PreOrder"}


def event_ld(c, key):
    url = BASE + "concert/" + c["id"] + "/"
    ev = {"@type": "MusicEvent", "@id": url + "#event", "name": c["title"], "url": url,
          "startDate": c["showISO"],
          "eventStatus": "https://schema.org/" + ("EventCancelled" if key == "cancelled" else "EventScheduled"),
          "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
          "location": {"@type": "Place", "name": c["venue"],
                       "address": {"@type": "PostalAddress", "addressLocality": c["city"], "addressCountry": "TW"}},
          "performer": {"@type": "MusicGroup", "name": c["artist"]},  # MusicGroup 也可指個人音樂人
          "image": [BASE + "assets/og.jpg"],
          "description": f'{c["artist"]}｜{c["dateLabel"]}｜{c["venue"]}。售票：{c["saleLabel"]}。票價：{c["price"]}。'}
    if key != "cancelled" and c["url"] and c["minPrice"]:
        offer = {"@type": "AggregateOffer", "url": c["url"], "priceCurrency": "TWD", "lowPrice": c["minPrice"]}
        # 「即將開賣」但時間已過、尚無官方結果時（key 會是 onsale 而原始 status 為 upcoming），不標庫存狀態
        if key in AVAIL and not (c["status"] == "upcoming" and key == "onsale"):
            offer["availability"] = "https://schema.org/" + AVAIL[key]
        if c["saleISO"]:
            offer["validFrom"] = c["saleISO"]
        ev["offers"] = offer
    return ev


def show_month(c):
    d = parse_iso(c["showISO"])
    return f"{d.year}/{d.month:02d}" if d else "日期未定"


def concert_row(c, up):
    key, label = status_info(c)
    return (f'<tr><td><a href="{up}concert/{c["id"]}/"><b>{E(c["artist"])}</b></a><br>'
            f'<span class="meta">{E(c["dateLabel"])}</span></td><td>{E(c["city"])}・{E(c["venue"])}</td>'
            f'<td>{E(c["saleLabel"])}</td><td><span class="badge {key}">{E(label)}</span></td></tr>')


ordered = sorted(concerts, key=lambda c: c["showISO"] or "9999")
for c in ordered:
    key, label = status_info(c)
    d = parse_iso(c["showISO"])
    yr = f"{d.year} " if d else ""
    title = f'{c["artist"]} {yr}{c["venue"]}演唱會：開賣時間、票價與售票平台'
    desc = (f'{c["artist"]}《{c["title"]}》{c["dateLabel"]}在{c["city"]}{c["venue"]}。'
            f'售票：{c["saleLabel"]}；票價 {c["price"]}；售票平台 {c["platform"]}。資料更新 {UPDATED}。')
    buy = (f'<a class="btn" href="{E(c["url"])}" target="_blank" rel="noopener">前往官方售票頁（{E(c["platform"])}）</a>'
           if c["url"] else '<a class="btn" aria-disabled="true">官方售票頁尚未公布</a>')
    if key == "cancelled" and c["url"]:
        buy = f'<a class="btn" href="{E(c["url"])}" target="_blank" rel="noopener">查看官方取消／退票公告</a>'
    release = (f'<tr><th>釋票</th><td>{E(c["releaseLabel"])}</td></tr>' if c["releaseLabel"] else "")
    src = (f'<a href="{E(c["sourceUrl"])}" target="_blank" rel="noopener">{E(c["source"])}</a>'
           if c["sourceUrl"] else E(c["source"]))
    same_city = [x for x in ordered if x["city"] == c["city"] and x["id"] != c["id"] and x["status"] != "cancelled"][:6]
    related = ("".join(f'<li><a href="../{x["id"]}/">{E(x["artist"])}</a>　<span class="meta">{E(x["dateLabel"])}・{E(x["venue"])}</span></li>'
                       for x in same_city))
    related_html = f'<h2>{E(c["city"])}其他場次</h2><ul>{related}</ul>' if related else ""
    body = f"""
<p class="meta"><a href="../">演唱會一覽</a> › {E(c["artist"])}</p>
<h1>{E(c["artist"])}｜{E(c["title"])}</h1>
<p><span class="badge {key}">{E(label)}</span>　<span class="meta">狀態以 {UPDATED} 資料判斷，實際票況以官方售票頁為準。</span></p>
<div class="table-wrap"><table class="kv"><tbody>
<tr><th>演出時間</th><td>{E(c["dateLabel"])}</td></tr>
<tr><th>場館</th><td>{E(c["venue"])}（{E(c["city"])}）</td></tr>
<tr><th>售票時間</th><td>{E(c["saleLabel"])}</td></tr>{release}
<tr><th>票價</th><td>{E(c["price"])}</td></tr>
<tr><th>售票平台</th><td>{E(c["platform"])}</td></tr>
<tr><th>注意事項</th><td>{E(c["note"])}</td></tr>
<tr><th>資料來源</th><td>{src}（資料更新 {UPDATED}）</td></tr>
</tbody></table></div>
<div class="actions">{buy}
<a class="btn ghost" href="../../?concert={c["id"]}">追蹤並設定開賣提醒</a>
<a class="btn ghost" href="webcal://t.letsfei.com/calendar.ics">訂閱開賣日曆</a>
<a class="btn ghost" href="../../#venues">{E(c["city"])}場館住宿</a></div>
<div class="box warn"><b>只在官方售票平台購票。</b>本站不賣票、不代購，也不會私訊要你付款；看到低價轉售、代搶或要求先匯款，請先看<a href="../../anti-fraud/">防詐騙聲明</a>。</div>
{related_html}
<p class="meta">本頁為公開資訊整理，非售票單位，內容以主辦單位與官方售票平台公告為準。另見<a href="../../disclaimer/">免責聲明</a>。</p>
"""
    page(f'concert/{c["id"]}/', title, desc, body, current="concert/", ld=[event_ld(c, key)] if c["showISO"] else [])

groups = {}
for c in ordered:
    groups.setdefault(show_month(c), []).append(c)
blocks = []
for m, items in groups.items():
    head = f'{m[:4]} 年 {int(m[5:])} 月演出' if m != "日期未定" else "日期未定"
    blocks.append(f'<h2>{head}</h2><div class="table-wrap"><table><thead><tr><th>藝人・演出</th><th>城市・場館</th><th>售票</th><th>狀態</th></tr></thead><tbody>'
                  + "".join(concert_row(c, "../") for c in items) + "</tbody></table></div>")
page("concert/", "台灣演唱會一覽：開賣時間、票價與售票平台",
     f"依演出月份整理台灣演唱會的開賣時間、票價與官方售票平台，共 {len(concerts)} 場，資料更新 {UPDATED}。", f"""
<h1>台灣演唱會一覽</h1>
<p class="lead">依演出月份排列，共 {len(concerts)} 場。點藝人名稱看單場的開賣時間、票價、售票平台與資料來源。</p>
<p class="meta">資料更新 {UPDATED}・狀態以更新當下判斷，票況以官方售票頁為準。想要倒數與日曆提醒，請回<a href="../">首頁</a>追蹤。</p>
{''.join(blocks)}
""", current="concert/",
     ld=[{"@type": "ItemList", "name": "台灣演唱會一覽", "itemListElement": [
         {"@type": "ListItem", "position": i + 1, "url": BASE + "concert/" + c["id"] + "/"} for i, c in enumerate(ordered)]}])

os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
open(os.path.join(ROOT, "assets", "pages.css"), "w", encoding="utf-8").write(CSS)
print("concerts:", n)
