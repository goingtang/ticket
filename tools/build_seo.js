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

const AVAIL = { onsale: "InStock", partial: "LimitedAvailability", soldout: "SoldOut", upcoming: "PreOrder" };
const events = CONCERTS.filter(c => c.showISO).map(c => {
  const ev = {
    "@type": "MusicEvent",
    "@id": BASE + "#concert-" + c.id,
    name: c.title,
    startDate: c.showISO,
    eventStatus: "https://schema.org/" + (c.status === "cancelled" ? "EventCancelled" : "EventScheduled"),
    eventAttendanceMode: "https://schema.org/OfflineEventAttendanceMode",
    location: { "@type": "Place", name: c.venue,
      address: { "@type": "PostalAddress", addressLocality: c.city, addressCountry: "TW" } },
    performer: { "@type": "MusicGroup", name: c.artist }, // schema.org：MusicGroup 也可指個人音樂人
    image: [BASE + "assets/og.jpg"],
    description: `${c.artist}｜${c.dateLabel}｜${c.venue}。售票：${c.saleLabel}。票價：${c.price}。資料更新 ${UPDATED}，以官方公告為準。`,
    url: BASE + "?concert=" + c.id,
  };
  if (c.status !== "cancelled" && c.url && c.minPrice) {
    ev.offers = { "@type": "AggregateOffer", url: c.url, priceCurrency: "TWD", lowPrice: c.minPrice };
    // 「即將開賣」但開賣時間已過、尚無官方結果時，不標示庫存狀態，避免誤導
    const stalePre = c.status === "upcoming" && c.saleISO && new Date(c.saleISO) < new Date();
    if (AVAIL[c.status] && !stalePre) ev.offers.availability = "https://schema.org/" + AVAIL[c.status];
    if (c.saleISO) ev.offers.validFrom = c.saleISO;
  }
  return ev;
});
const website = { "@type": "WebSite", "@id": BASE + "#website", name: SITE, url: BASE, inLanguage: "zh-TW",
  description: "台灣演唱會售票時間、倒數提醒與官方購票連結整理" };
const list = { "@type": "ItemList", name: "台灣演唱會開賣時間", dateModified: isoDate,
  itemListElement: events.map((e, i) => ({ "@type": "ListItem", position: i + 1, item: { "@id": e["@id"] } })) };
const json = JSON.stringify({ "@context": "https://schema.org", "@graph": [website, list, ...events] }).replace(/<\//g, "<\\/");
const block = `<!-- LD:BEGIN（由 tools/build_seo.js 產生，請勿手改） -->\n<script type="application/ld+json">${json}</script>\n<!-- LD:END -->`;
const re = /<!-- LD:BEGIN[\s\S]*?<!-- LD:END -->|<script type="application\/ld\+json">\{"@context":"https:\/\/schema.org","@type":"WebSite"[^\n]*<\/script>/;
if (!re.test(html)) throw new Error("找不到 JSON-LD 插入位置");
html = html.replace(re, block);
fs.writeFileSync(file, html);

const pages = ["", "guide/", "articles/", "articles/concert-ticket-reminder/", "sources/", "privacy/", "terms/", "disclaimer/", "anti-fraud/"];
const sitemap = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
  pages.filter(p => fs.existsSync(path.join(ROOT, p, "index.html")))
    .map(p => `  <url><loc>${BASE}${p}</loc><lastmod>${isoDate}</lastmod></url>`).join("\n") + "\n</urlset>\n";
fs.writeFileSync(path.join(ROOT, "sitemap.xml"), sitemap);
fs.writeFileSync(path.join(ROOT, "robots.txt"), `User-agent: *\nAllow: /\n\nSitemap: ${BASE}sitemap.xml\n`);
console.log(`JSON-LD: ${events.length} events, sitemap: ${sitemap.split("<url>").length - 1} urls`);
