// Vercel serverless function: the latest daily Brent oil price and this week's Bangladesh LNG headlines.
// GET /api/now -> { brent: { date, price, series: [[date, price], ...] }, news: [{ title, source, link, date }] }
// Both sources are free and need no key. The monthly report figures stay in dashboards/live.js
// (scripts/update_live.py); this only adds what changes between those updates.
'use strict';
const FRED = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILBRENTEU&cosd=';
const NEWS = 'https://news.google.com/rss/search?hl=en-BD&gl=BD&ceid=BD:en&q=';
const QUERY = 'Bangladesh LNG when:14d';
const UA = { 'User-Agent': 'Mozilla/5.0 (bangladesh-lng-dashboard)' };

async function brent() {
  const since = new Date(Date.now() - 90 * 864e5).toISOString().slice(0, 10);
  const r = await fetch(FRED + since, { headers: UA });
  if (!r.ok) throw new Error('FRED ' + r.status);
  const rows = (await r.text()).trim().split('\n').slice(1).map((l) => l.split(','))
    .filter(([, v]) => v && v !== '.' && !Number.isNaN(+v)).map(([d, v]) => [d, +v]);   // "." = market closed
  if (!rows.length) throw new Error('no Brent data');
  const [date, price] = rows[rows.length - 1];
  return { date, price, series: rows };
}

const unxml = (s) => String(s || '').replace(/<!\[CDATA\[|\]\]>/g, '').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').trim();
const tag = (item, t) => { const m = item.match(new RegExp('<' + t + '[^>]*>([\\s\\S]*?)</' + t + '>')); return m ? unxml(m[1]) : ''; };

async function news() {
  const r = await fetch(NEWS + encodeURIComponent(QUERY), { headers: UA });
  if (!r.ok) throw new Error('news ' + r.status);
  const items = (await r.text()).match(/<item>[\s\S]*?<\/item>/g) || [];
  const seen = new Set(), out = [];
  for (const it of items) {
    const source = tag(it, 'source'), title = tag(it, 'title').replace(new RegExp('\\s+-\\s+' + source.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '$'), '');
    const link = tag(it, 'link'), date = new Date(tag(it, 'pubDate'));
    if (!title || !/^https:\/\//.test(link) || seen.has(title.toLowerCase())) continue;
    seen.add(title.toLowerCase());
    out.push({ title, source, link, date: Number.isNaN(+date) ? null : date.toISOString() });
  }
  return out.sort((a, b) => String(b.date).localeCompare(String(a.date))).slice(0, 6);
}

module.exports = async (req, res) => {
  const [b, n] = await Promise.allSettled([brent(), news()]);
  if (b.status === 'rejected' && n.status === 'rejected') {
    res.setHeader('Cache-Control', 'no-store');
    res.status(502).json({ error: 'Price and news sources did not answer; try again later' });
    return;
  }
  res.setHeader('Cache-Control', 'public, s-maxage=1800, stale-while-revalidate=7200');
  res.status(200).json({ fetched_utc: new Date().toISOString(), brent: b.value || null, news: n.value || [] });
};
