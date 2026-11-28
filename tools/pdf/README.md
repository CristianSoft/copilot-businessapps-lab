# PDF Builder

Renders the repository's Markdown, including Mermaid diagrams, into one print-ready PDF with a cover page, table of contents, running header and page numbers. The style matches the minimalist navy and indigo look of my architecture diagrams.

```bash
cd tools/pdf
npm install
node build-pdf.cjs pdf.config.json
```

| File | Purpose |
|---|---|
| `build-pdf.cjs` | The builder: Markdown → HTML (marked) → Mermaid SVG → PDF (headless Edge/Chrome via puppeteer-core) |
| `pdf.config.json` | Title, version, output path and the ordered list of source files and folders |
| `package.json` | Dependencies |

Set `PDF_BROWSER` to a Chromium-based browser executable if Edge or Chrome is not in a standard location.

*Engineer Verduga*
