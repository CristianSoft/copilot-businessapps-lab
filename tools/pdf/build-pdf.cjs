#!/usr/bin/env node
/**
 * build-pdf.cjs — renders a repository's Markdown (including Mermaid diagrams)
 * into a single, print-ready PDF with a cover page and table of contents.
 *
 * Usage:
 *   node tools/pdf/build-pdf.cjs <config.json>
 *
 * Config (paths relative to the repository root):
 *   {
 *     "title": "…", "subtitle": "…", "output": "pdf/<name>.pdf",
 *     "sources": ["README.md", "docs", "technical/patterns"]   // files or folders
 *   }
 *
 * Requirements: Node 18+, packages `marked`, `mermaid`, `puppeteer-core`
 * (npm i marked@12 mermaid@11 puppeteer-core@23) and Microsoft Edge or Chrome.
 *
 * Author: Engineer Verduga
 */
const fs = require('fs');
const path = require('path');
const { marked } = require('marked');
const puppeteer = require('puppeteer-core');

const BROWSERS = [
  process.env.PDF_BROWSER,
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
].filter(Boolean);

function findBrowser() {
  const hit = BROWSERS.find((p) => fs.existsSync(p));
  if (!hit) throw new Error('No Edge/Chrome found. Set PDF_BROWSER to a Chromium executable.');
  return hit;
}

function collect(root, entry) {
  const abs = path.join(root, entry);
  if (!fs.existsSync(abs)) return [];
  const stat = fs.statSync(abs);
  if (stat.isFile()) return abs.endsWith('.md') ? [abs] : [];
  return fs
    .readdirSync(abs)
    .sort((a, b) => {
      // README first inside every folder, then natural order
      if (/^readme\.md$/i.test(a)) return -1;
      if (/^readme\.md$/i.test(b)) return 1;
      return a.localeCompare(b, 'en', { numeric: true });
    })
    .flatMap((child) => collect(root, path.join(entry, child)));
}

function escapeHtml(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function renderMarkdown(md) {
  const renderer = new marked.Renderer();
  renderer.code = (code, lang) => {
    if ((lang || '').trim() === 'mermaid') return `<pre class="mermaid">${escapeHtml(code)}</pre>`;
    return `<pre class="code"><span class="lang">${escapeHtml(lang || '')}</span><code>${escapeHtml(code)}</code></pre>`;
  };
  return marked.parse(md, { renderer, gfm: true });
}

const CSS = `
* { box-sizing: border-box; }
html, body { background: #ffffff; }
body { font-family: 'Segoe UI', Inter, Arial, sans-serif; color: #1b2240; font-size: 10.2pt; line-height: 1.55; }
h1, h2, h3, h4 { color: #1b2240; font-weight: 600; line-height: 1.25; page-break-after: avoid; }
h1 { font-size: 21pt; margin: 0 0 6mm; padding-bottom: 3mm; border-bottom: 1.5px solid #1b2240; }
h2 { font-size: 14pt; margin: 8mm 0 3mm; }
h3 { font-size: 11.5pt; margin: 6mm 0 2mm; color: #2a3160; }
h4 { font-size: 10.5pt; margin: 4mm 0 1.5mm; color: #5b5bd6; letter-spacing: .02em; }
a { color: #5b5bd6; text-decoration: none; }
p, li { orphans: 3; widows: 3; }
blockquote { margin: 4mm 0; padding: 2.5mm 4mm; border-left: 3px solid #5b5bd6; background: #f4f5fc; color: #2a3160; }
blockquote p { margin: 0; }
table { width: 100%; border-collapse: collapse; margin: 3mm 0 5mm; font-size: 9pt; page-break-inside: auto; }
th { text-align: left; font-weight: 600; text-transform: uppercase; letter-spacing: .06em; font-size: 7.8pt; color: #5b5bd6; border-bottom: 1.5px solid #1b2240; padding: 2mm 2mm; }
td { border-bottom: 1px solid #e3e5ef; padding: 1.8mm 2mm; vertical-align: top; }
tr { page-break-inside: avoid; }
code { font-family: 'Cascadia Code', Consolas, monospace; font-size: 8.6pt; background: #f1f2f8; padding: .3mm 1mm; border-radius: 2px; }
pre.code { position: relative; background: #f6f7fb; border: 1px solid #e3e5ef; border-radius: 4px; padding: 4mm; font-size: 8.2pt; line-height: 1.45; white-space: pre-wrap; word-break: break-word; page-break-inside: auto; }
pre.code code { background: none; padding: 0; }
pre.code .lang { position: absolute; top: 1mm; right: 2mm; font-size: 6.5pt; letter-spacing: .12em; text-transform: uppercase; color: #8a90b0; font-family: 'Segoe UI', sans-serif; }
pre.mermaid { font-family: 'Segoe UI', Inter, Arial, sans-serif; white-space: normal; text-align: center; background: #fff; border: 1px solid #e3e5ef; border-radius: 4px; padding: 4mm; page-break-inside: avoid; }
pre.mermaid svg { max-height: 225mm; }
hr { border: none; border-top: 1px solid #e3e5ef; margin: 6mm 0; }
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: space-between; page-break-after: always; }
.cover .label { font-size: 8.5pt; letter-spacing: .32em; text-transform: uppercase; color: #5b5bd6; font-weight: 600; }
.cover .title { font-size: 32pt; font-weight: 700; line-height: 1.12; margin: 6mm 0 4mm; border: none; }
.cover .subtitle { font-size: 13pt; color: #4a5175; max-width: 150mm; }
.cover .rule { width: 26mm; height: 3px; background: #5b5bd6; margin: 10mm 0; }
.cover .meta { font-size: 9pt; color: #4a5175; line-height: 1.8; }
.cover .meta b { color: #1b2240; }
.cover .foot { font-size: 7.5pt; letter-spacing: .28em; text-transform: uppercase; color: #8a90b0; }
.toc { page-break-after: always; }
.toc h1 { border: none; }
.toc ol { list-style: none; padding: 0; counter-reset: item; }
.toc li { counter-increment: item; padding: 1.6mm 0; border-bottom: 1px solid #eceef5; font-size: 10pt; }
.toc li::before { content: counter(item, decimal-leading-zero); color: #5b5bd6; font-weight: 600; margin-right: 4mm; font-size: 8.5pt; letter-spacing: .08em; }
.toc .src { float: right; color: #8a90b0; font-size: 7.5pt; font-family: Consolas, monospace; }
section.doc { page-break-before: always; }
section.doc .src { font-size: 7pt; letter-spacing: .2em; text-transform: uppercase; color: #8a90b0; margin-bottom: 3mm; }
`;

const MERMAID_INIT = {
  startOnLoad: false,
  theme: 'base',
  securityLevel: 'loose',
  flowchart: { htmlLabels: true, curve: 'basis', useMaxWidth: true },
  fontFamily: 'Segoe UI, Inter, Arial, sans-serif',
  themeVariables: {
    fontFamily: 'Segoe UI, Inter, Arial, sans-serif',
    primaryColor: '#ffffff',
    primaryTextColor: '#1b2240',
    primaryBorderColor: '#1b2240',
    lineColor: '#5b5bd6',
    secondaryColor: '#eef0fb',
    tertiaryColor: '#f6f7fb',
  },
};

async function main() {
  const configPath = path.resolve(process.argv[2] || 'tools/pdf/pdf.config.json');
  const config = JSON.parse(fs.readFileSync(configPath, 'utf8'));
  const root = path.resolve(path.dirname(configPath), config.root || '../..');
  const files = config.sources.flatMap((s) => collect(root, s));
  if (!files.length) throw new Error('No Markdown sources found.');

  const sections = files.map((file) => {
    const md = fs.readFileSync(file, 'utf8');
    const rel = path.relative(root, file).replace(/\\/g, '/');
    const heading = (md.match(/^#\s+(.+)$/m) || [null, rel])[1].replace(/[`*]/g, '');
    return { rel, heading, html: renderMarkdown(md) };
  });

  const today = new Date().toISOString().slice(0, 10);
  const version = config.version || today;
  const cover = `
  <div class="cover">
    <div>
      <div class="label">${escapeHtml(config.label || 'Technical Documentation')}</div>
      <h1 class="title">${escapeHtml(config.title)}</h1>
      <div class="subtitle">${escapeHtml(config.subtitle || '')}</div>
      <div class="rule"></div>
      <div class="meta">
        <b>Author</b> &nbsp; Engineer Verduga<br/>
        <b>Version</b> &nbsp; ${escapeHtml(version)}<br/>
        <b>Generated</b> &nbsp; ${today}<br/>
        <b>Repository</b> &nbsp; ${escapeHtml(config.repository || '')}
      </div>
    </div>
    <div class="foot">Engineer Verduga · Microsoft Business Applications · Architecture &amp; AI</div>
  </div>`;
  const toc = `<div class="toc"><h1>Contents</h1><ol>${sections
    .map((s) => `<li>${escapeHtml(s.heading)}<span class="src">${escapeHtml(s.rel)}</span></li>`)
    .join('')}</ol></div>`;
  const body = sections
    .map((s) => `<section class="doc"><div class="src">${escapeHtml(s.rel)}</div>${s.html}</section>`)
    .join('\n');

  const mermaidJs = fs.readFileSync(require.resolve('mermaid/dist/mermaid.min.js'), 'utf8');
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head>
  <body>${cover}${toc}${body}
  <script>${mermaidJs}</script>
  <script>
    mermaid.initialize(${JSON.stringify(MERMAID_INIT)});
    mermaid.run({ querySelector: 'pre.mermaid', suppressErrors: true })
      .then(() => { window.__done = true; })
      .catch((e) => { console.error(e); window.__done = true; });
  </script></body></html>`;

  const browser = await puppeteer.launch({ executablePath: findBrowser(), headless: true, args: ['--no-sandbox'] });
  try {
    const page = await browser.newPage();
    page.on('console', (m) => m.type() === 'error' && console.warn('[page]', m.text()));
    await page.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: 'light' }]);
    await page.setContent(html, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction('window.__done === true', { timeout: 180000 });
    const failed = await page.$$eval('pre.mermaid', (els) => els.filter((e) => !e.querySelector('svg')).length);
    if (failed) console.warn(`warning: ${failed} Mermaid diagram(s) did not render`);
    if (process.env.PDF_PREVIEW) {
      await page.setViewport({ width: 794, height: 1123 });
      const total = await page.evaluate(() => document.body.scrollHeight);
      const n = Math.min(Number(process.env.PDF_PREVIEW_PAGES || 6), Math.ceil(total / 1123));
      const start = Number(process.env.PDF_PREVIEW_START || 0);
      for (let i = 0; i < n; i++) {
        const y = (start + i) * 1123;
        if (y >= total) break;
        await page.screenshot({ path: `${process.env.PDF_PREVIEW}-${i}.png`, clip: { x: 0, y, width: 794, height: Math.min(1123, total - y) } });
      }
    }
    const out = path.join(root, config.output);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    await page.pdf({
      path: out,
      format: 'A4',
      printBackground: true,
      displayHeaderFooter: true,
      headerTemplate: `<div style="width:100%;font-size:6.5pt;letter-spacing:.25em;text-transform:uppercase;color:#8a90b0;padding:0 18mm;font-family:Segoe UI,sans-serif;">${escapeHtml(config.title)}</div>`,
      footerTemplate: `<div style="width:100%;font-size:6.5pt;color:#8a90b0;padding:0 18mm;font-family:Segoe UI,sans-serif;display:flex;justify-content:space-between;"><span>Engineer Verduga · v${escapeHtml(version)}</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`,
      margin: { top: '20mm', bottom: '18mm', left: '18mm', right: '18mm' },
    });
    console.log(`PDF written: ${path.relative(process.cwd(), out)} (${sections.length} documents)`);
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
