// Real source screens: open the page, highlight the quoted figure in gold, screenshot 1920x1080 around it.
const { chromium } = require('playwright');
const OUT = '/home/user/Btube/first100k/assets/receipts/';
const ONLY = process.argv.slice(2);
const SRC0 = [
  ['loan',      'https://www.repairerdrivennews.com/2026/10/13/reports-show-record-high-vehicle-financing-trends-and-steady-sales-in-resilient-market/', ['44,664']],
  ['term84',    'https://www.repairerdrivennews.com/2026/10/13/reports-show-record-high-vehicle-financing-trends-and-steady-sales-in-resilient-market/', ['25.5%']],
  ['usedapr',   'https://www.click2houston.com/news/local/2026/10/19/new-car-payments-hit-record-787-a-month-as-buyers-take-on-longer-loans-report-finds/', ['10.6', '7.0', '7%']],
  ['insurance', 'https://www.lendingtree.com/car-insurance/how-much-does-car-insurance-cost/', ['$188/mo for full coverage']],
  ['aaa',       'https://mwg.aaa.com/news/press-release/september-15-2026', ['12,863']],
  ['aaadep',    'https://mwg.aaa.com/news/press-release/september-15-2026', ['4,422']],
  ['insurify',  'https://insurify.com/report/auto-insurance/2020/', ['2,144']],
  ['sp500',     'https://www.fool.com/research/sp-500-annual-returns/', ['6.64%']],
  ['negeq',     'https://www.carpro.com/blog/edmunds-car-buyers-are-getting-deeper-upside-down?hs_amp=true', ['29.1', '7,107']],
];
const SRC = ONLY.length ? SRC0.filter(x => ONLY.includes(x[0])) : SRC0;
(async () => {
  const b = await chromium.launch();
  for (const [name, url, needles] of SRC) {
    const pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36' });
    try {
      await pg.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 }); await pg.waitForTimeout(4000);
      const hit = await pg.evaluate(([needles, process_zoom]) => {
        document.querySelectorAll('body *').forEach(e => { const cs = getComputedStyle(e); if ((cs.position === 'fixed' || cs.position === 'sticky') && e.tagName !== 'HTML') e.remove(); });
        const AD = /(^|[\s_-])(ad|ads|advert|advertisement|sponsor|sponsored|promo|banner|taboola|outbrain|dfp|gpt)([\s_-]|$)/i;
        document.querySelectorAll('iframe,video,ins,aside,[data-ad],[id^=google_ads],[class*=jwplayer],[class*=video-player],[class*=sticky]').forEach(e => e.remove());
        document.querySelectorAll('body *').forEach(e => { const c = (typeof e.className === 'string' ? e.className : '') + ' ' + (e.id || '');
          if (AD.test(c)) e.remove(); else if (/^\s*advertisement\s*$/i.test(e.textContent || '') && e.children.length < 3) e.remove(); });
        document.querySelectorAll('img').forEach(im => { const a = im.closest('a'); if (a && a.href && !a.href.includes(location.hostname)) a.remove(); });   // off-site image links = display ads
        document.body.style.overflow = 'auto'; document.documentElement.style.zoom = process_zoom; document.documentElement.style.overflow = 'auto';
        for (const sel of ['[id*=cookie]','[class*=cookie]','[id*=consent]','[class*=consent]','[class*=modal]','[class*=popup]']) document.querySelectorAll(sel).forEach(e => { if (e.offsetHeight < 900) e.remove(); });
        const found = [];
        for (const n of needles) {
          const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let t;
          while ((t = w.nextNode())) { const i = t.data.indexOf(n); if (i < 0 || !t.parentElement || t.parentElement.closest('script,style,nav,header,footer')) continue;
            // highlight the whole sentence containing the figure
            const s = t.data, a = Math.max(s.lastIndexOf('. ', i) + 1, 0), e2 = s.indexOf('. ', i); const z = e2 < 0 ? s.length : e2 + 1;
            const r = document.createRange(); r.setStart(t, a); r.setEnd(t, z); const m = document.createElement('mark');
            m.style.cssText = 'background:rgba(255,210,31,.6);color:inherit;padding:2px 0'; r.surroundContents(m); found.push(m); break; }
        }
        if (!found.length) return null;
        found[0].scrollIntoView({ block: 'center' }); return found.length; }, [needles, 1.7]);
      if (!hit) { console.log(name, 'NOT FOUND'); await pg.screenshot({ path: OUT + name + '_miss.png' }); continue; }
      await pg.waitForTimeout(2500);
      await pg.evaluate(() => { document.querySelectorAll('body *').forEach(e => { const cs = getComputedStyle(e);
        if ((cs.position === 'fixed' || cs.position === 'sticky' || /video|player|float/i.test((typeof e.className === 'string' ? e.className : '') + e.id)) && !e.querySelector('mark')) e.remove(); });
        document.querySelectorAll('video,iframe').forEach(e => e.remove()); });
      await pg.waitForTimeout(500); await pg.screenshot({ path: OUT + name + '.png' }); console.log(name, 'ok', hit);
    } catch (e) { console.log(name, 'ERR', e.message.split('\n')[0]); }
    await pg.close();
  }
  await b.close();
})();
