# 演唱會搶票日曆提醒（公開版）

台灣演唱會售票時間、開賣倒數、.ics 日曆提醒、場館交通與住宿整理的單頁網站。

- 主檔：`index.html`（單一 HTML，圖片已內嵌，可直接用瀏覽器開啟或部署到 GitHub Pages）
- 網站：https://t.letsfei.com/
- 資料更新：2026/12/15

售票資訊以主辦單位與官方售票平台公告為準。

## 更新演出資料的流程

1. 修改 `index.html` 裡的 `CONCERTS` 與 `UPDATED`。
2. 重新產生子頁面與訂閱日曆：

   ```bash
   python3 tools/gen_pages.py
   python3 tools/build_calendar.py
   node tools/build_seo.js
   ```

3. 一起提交 `index.html`、各子頁面（含 `concert/` 單場頁）、`calendar.ics`、`sitemap.xml` 與 `robots.txt`。

訂閱網址：`webcal://t.letsfei.com/calendar.ics`（日曆 App 約每 6 小時同步一次）。

## 每週開賣總覽

流程見 [WEEKLY.md](WEEKLY.md)：`python3 tools/weekly.py` 產生草稿 → 改寫 TODO → `draft: false` → 重跑產生器。

## PWA（加到主畫面）

- `manifest.webmanifest`：App 名稱、圖示、捷徑。
- `sw.js`：離線快取。網頁與 `calendar.ics` 採「網路優先」，靜態檔採「快取優先、背景更新」。
- 圖示由 `python3 tools/make_icons.py` 產生到 `assets/icons/`。
- 修改 `sw.js` 的快取清單或策略時，請調高檔案開頭的 `VERSION`。
