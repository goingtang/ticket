#!/usr/bin/env node
/* 產生首頁的 SEO 結構化資料（WebSite + 每場 MusicEvent）、sitemap.xml 與 robots.txt。
 * 用法：node tools/build_seo.js
 * 資料讀自 index.html 的 CONCERTS 與 UPDATED；只輸出已查證的欄位，不填推估值。 */
const fs = require("fs"), path = require("path");
const ROOT = process.argv[2] || path.join(__dirname, "..");
const BASE = "https://t.letsfei.com/";
const SITE = "演唱會搶票日曆提醒";
const file = path.join(ROOT, "index.html");
let html = fs.readFileSync(file, "utf8");
const CONCERTS = Function('"use strict";return ' + html.match(/var CONCERTS = (\[[\s\S]*?\n\]);/)[1])();
const UPDATED = html.match(/var UPDATED = "([^"]+)"/)[1];
const isoDate = UPDATED.replace(/\//g, "-");

const website = { "@type": "WebSite", "@id": BASE + "#website", name: SITE, url: BASE, inLanguage: "zh-TW",
  description: "台灣演唱會售票時間、倒數提醒與官方購票連結整理" };
// 每場的 MusicEvent 放在各自的單場頁（tools/gen_pages.py 產生），首頁只列清單
const ordered = CONCERTS.slice().sort((a, b) => (a.showISO || "9999").localeCompare(b.showISO || "9999"));
const list = { "@type": "ItemList", name: "台灣演唱會開賣時間", dateModified: isoDate,
  itemListElement: ordered.map((c, i) => ({ "@type": "ListItem", position: i + 1, url: BASE + "concert/" + c.id + "/" })) };
const json = JSON.stringify({ "@context": "https://schema.org", "@graph": [website, list] }).replace(/<\//g, "<\\/");
const block = `<!-- LD:BEGIN（由 tools/build_seo.js 產生，請勿手改） -->\n<script type="application/ld+json">${json}</script>\n<!-- LD:END -->`;
const re = /<!-- LD:BEGIN[\s\S]*?<!-- LD:END -->|<script type="application\/ld\+json">\{"@context":"https:\/\/schema.org","@type":"WebSite"[^\n]*<\/script>/;
if (!re.test(html)) throw new Error("找不到 JSON-LD 插入位置");
html = html.replace(re, block);
fs.writeFileSync(file, html);

const articleDirs = fs.readdirSync(path.join(ROOT, "articles"), { withFileTypes: true })
  .filter(d => d.isDirectory()).map(d => "articles/" + d.name + "/");
const pages = ["", "concert/", ...ordered.map(c => "concert/" + c.id + "/"), "guide/", "articles/", ...articleDirs,
  "sources/", "privacy/", "terms/", "disclaimer/", "anti-fraud/"];
const sitemap = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
  pages.filter(p => fs.existsSync(path.join(ROOT, p, "index.html")))
    .map(p => `  <url><loc>${BASE}${p}</loc><lastmod>${isoDate}</lastmod></url>`).join("\n") + "\n</urlset>\n";
fs.writeFileSync(path.join(ROOT, "sitemap.xml"), sitemap);
fs.writeFileSync(path.join(ROOT, "robots.txt"), `User-agent: *\nAllow: /\n\nSitemap: ${BASE}sitemap.xml\n`);
console.log(`JSON-LD: ItemList ${ordered.length}, sitemap: ${sitemap.split("<url>").length - 1} urls`);
