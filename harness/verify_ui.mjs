#!/usr/bin/env node
/**
 * Cairn AI Motif-UI Deterministic Frontend Verifier Harness
 *
 * Pipeline per candidate:
 *   1. Strict TypeScript typecheck (`tsc --noEmit` via TypeScript Compiler API)
 *   2. Real production bundle (`vite build` + `@vitejs/plugin-react`)
 *   3. Ephemeral localhost HTTP server + headless Chrome (`playwright-core`)
 *      across Desktop (1440x900) and Mobile (390x844):
 *      - runtime_clean
 *      - responsive_clean
 *      - wcag_contrast_clean
 *      - a11y_clean
 *      - anti_slop_clean
 *      - behavior_passed (deterministic Playwright interaction checks)
 *   4. Dense shaped RLVR reward in [0.0, 1.0].
 */

import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import ts from 'typescript';
import { build as viteBuild } from 'vite';
import react from '@vitejs/plugin-react';
import { chromium } from 'playwright-core';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const WORK_ROOT = path.join(__dirname, '.work');

const DEFAULT_CHROME_PATH =
  process.env.MOTIF_UI_CHROME_PATH ||
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.woff2': 'font/woff2',
  '.woff': 'font/woff',
  '.txt': 'text/plain; charset=utf-8',
};

const INDEX_HTML_TEMPLATE = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="color-scheme" content="light dark" />
    <title>Cairn Motif-UI Verifier</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
`;

const MAIN_TSX_TEMPLATE = `import React from 'react';
import ReactDOM from 'react-dom/client';
import './styles.css';
import App from './App';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
`;

const TSCONFIG_TEMPLATE = {
  compilerOptions: {
    target: 'ES2022',
    lib: ['ES2022', 'DOM', 'DOM.Iterable'],
    module: 'ESNext',
    moduleResolution: 'bundler',
    jsx: 'react-jsx',
    strict: true,
    noEmit: true,
    isolatedModules: true,
    skipLibCheck: true,
    esModuleInterop: true,
    resolveJsonModule: true,
    forceConsistentCasingInFileNames: true,
    typeRoots: ['../../node_modules/@types'],
  },
  include: ['src'],
};

export function computeShapedReward({
  typecheck_ok,
  build_ok,
  runtime_clean,
  responsive_clean,
  wcag_contrast_clean,
  a11y_clean,
  anti_slop_clean,
  behavior_passed,
}) {
  if (!typecheck_ok || !build_ok) {
    return 0.0;
  }
  let score = 0.2;
  if (runtime_clean) score += 0.15;
  if (responsive_clean) score += 0.15;
  if (wcag_contrast_clean) score += 0.15;
  if (a11y_clean) score += 0.1;
  if (anti_slop_clean) score += 0.1;
  if (runtime_clean && behavior_passed) score += 0.15;
  return Math.round(score * 10000) / 10000;
}

function createWorkspace(appTsx, stylesCss) {
  fs.mkdirSync(WORK_ROOT, { recursive: true });
  const runId = `run-${Date.now()}-${crypto.randomBytes(4).toString('hex')}`;
  const workDir = path.join(WORK_ROOT, runId);
  const srcDir = path.join(workDir, 'src');
  fs.mkdirSync(srcDir, { recursive: true });

  fs.writeFileSync(path.join(workDir, 'index.html'), INDEX_HTML_TEMPLATE, 'utf8');
  fs.writeFileSync(
    path.join(workDir, 'tsconfig.json'),
    JSON.stringify(TSCONFIG_TEMPLATE, null, 2),
    'utf8',
  );
  fs.writeFileSync(path.join(srcDir, 'main.tsx'), MAIN_TSX_TEMPLATE, 'utf8');
  fs.writeFileSync(path.join(srcDir, 'App.tsx'), appTsx ?? '', 'utf8');
  fs.writeFileSync(path.join(srcDir, 'styles.css'), stylesCss ?? '', 'utf8');
  return workDir;
}

function cleanupWorkspace(workDir) {
  if (!workDir) return;
  try {
    fs.rmSync(workDir, { recursive: true, force: true, maxRetries: 3, retryDelay: 50 });
  } catch {
    // Best-effort cleanup on Windows
  }
}

function runTypecheck(workDir, libSourceCache) {
  const t0 = performance.now();
  const tsconfigPath = path.join(workDir, 'tsconfig.json');
  const readResult = ts.readConfigFile(tsconfigPath, ts.sys.readFile);
  if (readResult.error) {
    const msg = ts.flattenDiagnosticMessageText(readResult.error.messageText, '\n');
    return {
      ok: false,
      errors: [msg],
      elapsed_ms: Math.round(performance.now() - t0),
    };
  }

  const parsed = ts.parseJsonConfigFileContent(
    readResult.config,
    ts.sys,
    workDir,
    undefined,
    tsconfigPath,
  );

  const normalizedWorkDir = path.resolve(workDir).toLowerCase();
  const baseHost = ts.createCompilerHost(parsed.options);
  const origGetSourceFile = baseHost.getSourceFile.bind(baseHost);
  baseHost.getSourceFile = (fileName, languageVersion, onError, shouldCreateNew) => {
    const resolved = path.resolve(fileName).toLowerCase();
    const isWorkspaceFile = resolved.startsWith(normalizedWorkDir);
    if (!isWorkspaceFile && libSourceCache.has(resolved)) {
      return libSourceCache.get(resolved);
    }
    const sf = origGetSourceFile(fileName, languageVersion, onError, shouldCreateNew);
    if (!isWorkspaceFile && sf) {
      libSourceCache.set(resolved, sf);
    }
    return sf;
  };

  const program = ts.createProgram(parsed.fileNames, parsed.options, baseHost);
  const diagnostics = ts.getPreEmitDiagnostics(program);

  const errors = [];
  for (const d of diagnostics) {
    if (d.category !== ts.DiagnosticCategory.Error) continue;
    const message = ts.flattenDiagnosticMessageText(d.messageText, '\n');
    if (d.file && typeof d.start === 'number') {
      const { line, character } = d.file.getLineAndCharacterOfPosition(d.start);
      const rel = path.relative(workDir, d.file.fileName).replaceAll('\\', '/');
      errors.push(`${rel}(${line + 1},${character + 1}): error TS${d.code}: ${message}`);
    } else {
      errors.push(`error TS${d.code}: ${message}`);
    }
  }

  return {
    ok: errors.length === 0,
    errors,
    elapsed_ms: Math.round(performance.now() - t0),
  };
}

async function runViteBuild(workDir) {
  const t0 = performance.now();
  try {
    await viteBuild({
      root: workDir,
      configFile: false,
      base: '/',
      logLevel: 'silent',
      plugins: [react()],
      resolve: {
        dedupe: ['react', 'react-dom'],
      },
      build: {
        outDir: 'dist',
        emptyOutDir: true,
        minify: false,
        sourcemap: false,
        reportCompressedSize: false,
      },
    });
    const indexHtml = path.join(workDir, 'dist', 'index.html');
    const ok = fs.existsSync(indexHtml);
    return {
      ok,
      error: ok ? '' : 'Vite build completed without emitting dist/index.html',
      elapsed_ms: Math.round(performance.now() - t0),
    };
  } catch (err) {
    return {
      ok: false,
      error: err instanceof Error ? err.message : String(err),
      elapsed_ms: Math.round(performance.now() - t0),
    };
  }
}

function startDistServer(distDir) {
  return new Promise((resolve, reject) => {
    const absDist = path.resolve(distDir);
    const server = http.createServer((req, res) => {
      const reqUrl = new URL(req.url || '/', 'http://127.0.0.1');
      let pathname = decodeURIComponent(reqUrl.pathname);
      if (pathname === '/favicon.ico') {
        res.writeHead(204);
        res.end();
        return;
      }
      if (pathname === '/' || pathname === '') {
        pathname = '/index.html';
      }
      const target = path.resolve(absDist, `.${pathname}`);
      if (!target.startsWith(absDist) || !fs.existsSync(target) || fs.statSync(target).isDirectory()) {
        res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
        res.end('Not found');
        return;
      }
      const ext = path.extname(target).toLowerCase();
      res.writeHead(200, {
        'Content-Type': MIME_TYPES[ext] || 'application/octet-stream',
        'Cache-Control': 'no-store',
      });
      fs.createReadStream(target).pipe(res);
    });
    server.on('error', reject);
    server.listen(0, '127.0.0.1', () => {
      const addr = server.address();
      if (!addr || typeof addr === 'string') {
        reject(new Error('Failed to obtain ephemeral server port'));
        return;
      }
      resolve({
        server,
        url: `http://127.0.0.1:${addr.port}/`,
      });
    });
  });
}

function stopServer(server) {
  if (!server) return Promise.resolve();
  return new Promise((resolve) => {
    server.close(() => resolve());
  });
}

/**
 * In-page DOM audit executed in Chromium on each viewport.
 */
function runDomAuditInPage() {
  const rootEl = document.getElementById('root');
  const rootHasContent = Boolean(rootEl && rootEl.innerHTML.trim().length > 0);

  // 1. Responsive horizontal overflow
  const scrollWidth = document.documentElement.scrollWidth;
  const innerWidth = window.innerWidth;
  const overflow = scrollWidth > innerWidth + 1;

  // Color parser using fast rgb/rgba regex + 1x1 canvas fallback for CSS Color 4 (oklch, color(), etc.)
  const canvas = document.createElement('canvas');
  canvas.width = 1;
  canvas.height = 1;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });

  function parseColor(cssColor) {
    if (!cssColor || cssColor === 'transparent') return [0, 0, 0, 0];
    const m = cssColor.match(
      /^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,/]\s*([\d.]+%?))?\s*\)$/i,
    );
    if (m) {
      let alpha = 1;
      if (m[4] !== undefined) {
        alpha = m[4].endsWith('%') ? parseFloat(m[4]) / 100 : parseFloat(m[4]);
      }
      return [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3]), Math.max(0, Math.min(1, alpha))];
    }
    if (!ctx) return [0, 0, 0, 1];
    ctx.clearRect(0, 0, 1, 1);
    ctx.fillStyle = 'rgba(0, 0, 0, 0)';
    ctx.fillStyle = cssColor;
    ctx.fillRect(0, 0, 1, 1);
    const data = ctx.getImageData(0, 0, 1, 1).data;
    return [data[0], data[1], data[2], data[3] / 255];
  }

  function compositeOver(src, dst) {
    const a = src[3];
    if (a <= 0) return dst;
    if (a >= 1) return [src[0], src[1], src[2], 1];
    return [
      src[0] * a + dst[0] * (1 - a),
      src[1] * a + dst[1] * (1 - a),
      src[2] * a + dst[2] * (1 - a),
      1,
    ];
  }

  function relativeLuminance(rgb) {
    const lin = (c) => {
      const s = Math.max(0, Math.min(1, c / 255));
      return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
    };
    return 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2]);
  }

  function contrastRatio(c1, c2) {
    const l1 = relativeLuminance(c1);
    const l2 = relativeLuminance(c2);
    const bright = Math.max(l1, l2);
    const dark = Math.min(l1, l2);
    return (bright + 0.05) / (dark + 0.05);
  }

  function describeElement(el) {
    if (!el || el.nodeType !== 1) return 'unknown';
    const tag = el.tagName.toLowerCase();
    const id = el.id ? `#${el.id}` : '';
    const cls =
      typeof el.className === 'string' && el.className.trim()
        ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.')
        : '';
    return `${tag}${id}${cls}`;
  }

  function isElementHidden(el) {
    let cur = el;
    while (cur && cur.nodeType === 1) {
      if (cur.hasAttribute('hidden')) return true;
      if (cur.tagName === 'DIALOG' && !cur.open) return true;
      const cs = getComputedStyle(cur);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) {
        return true;
      }
      if (cs.clipPath && cs.clipPath.includes('inset(50%)')) return true;
      const rect = cur.getBoundingClientRect();
      if (
        rect.width <= 1 &&
        rect.height <= 1 &&
        (cs.overflow === 'hidden' || cs.overflow === 'clip')
      ) {
        return true;
      }
      cur = cur.parentElement;
    }
    return false;
  }

  function getEffectiveBackground(el) {
    const chain = [];
    let cur = el;
    while (cur && cur.nodeType === 1) {
      chain.push(cur);
      cur = cur.parentElement;
    }
    chain.reverse(); // html -> ... -> el
    let bg = [255, 255, 255, 1];
    for (const node of chain) {
      const cs = getComputedStyle(node);
      const c = parseColor(cs.backgroundColor);
      const op = parseFloat(cs.opacity);
      const effOp = Number.isFinite(op) ? op : 1;
      if (c[3] > 0) {
        bg = compositeOver([c[0], c[1], c[2], c[3] * effOp], bg);
      }
    }
    return bg;
  }

  function getCumulativeOpacity(el) {
    let op = 1;
    let cur = el;
    while (cur && cur.nodeType === 1) {
      const v = parseFloat(getComputedStyle(cur).opacity);
      if (Number.isFinite(v)) op *= v;
      cur = cur.parentElement;
    }
    return op;
  }

  // 2. WCAG 2.1 AA Contrast Check across all visible text nodes
  const contrastFailures = [];
  let textNodesChecked = 0;
  const skipTags = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'TITLE', 'OPTION', 'OPTGROUP']);
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    const text = (node.nodeValue || '').trim();
    if (!text) continue;
    const parent = node.parentElement;
    if (!parent || skipTags.has(parent.tagName)) continue;
    if (parent.closest(':disabled, [aria-disabled="true"]')) continue;
    if (isElementHidden(parent)) continue;

    const range = document.createRange();
    range.selectNodeContents(node);
    const rect = range.getBoundingClientRect();
    if (rect.width < 1 || rect.height < 1) continue;

    const cs = getComputedStyle(parent);
    const fgRaw = parseColor(cs.color);
    const bg = getEffectiveBackground(parent);
    const cumOp = getCumulativeOpacity(parent);
    const fg = compositeOver([fgRaw[0], fgRaw[1], fgRaw[2], fgRaw[3] * cumOp], bg);

    const fontSizePx = parseFloat(cs.fontSize) || 16;
    const rawWeight = cs.fontWeight;
    const fontWeight = rawWeight === 'bold' ? 700 : parseInt(rawWeight, 10) || 400;
    const isLargeText = fontSizePx >= 24 || (fontSizePx >= 18.66 && fontWeight >= 700);
    const required = isLargeText ? 3.0 : 4.5;
    const ratio = contrastRatio(fg, bg);
    textNodesChecked += 1;

    if (ratio + 0.01 < required) {
      contrastFailures.push({
        selector: describeElement(parent),
        text: text.slice(0, 60),
        ratio: Math.round(ratio * 100) / 100,
        required,
        fontSizePx: Math.round(fontSizePx * 10) / 10,
        fg: `rgb(${Math.round(fg[0])}, ${Math.round(fg[1])}, ${Math.round(fg[2])})`,
        bg: `rgb(${Math.round(bg[0])}, ${Math.round(bg[1])}, ${Math.round(bg[2])})`,
      });
    }
  }

  // Also check contrast on visible form inputs/selects/textareas with explicit values
  for (const ctrl of document.querySelectorAll('input, textarea, select')) {
    if (ctrl.tagName === 'INPUT' && ['hidden', 'checkbox', 'radio', 'range', 'color'].includes(ctrl.type)) {
      continue;
    }
    if (ctrl.disabled || ctrl.getAttribute('aria-disabled') === 'true') continue;
    if (isElementHidden(ctrl)) continue;
    const rect = ctrl.getBoundingClientRect();
    if (rect.width < 1 || rect.height < 1) continue;
    const cs = getComputedStyle(ctrl);
    const fgRaw = parseColor(cs.color);
    const bg = getEffectiveBackground(ctrl);
    const fg = compositeOver([fgRaw[0], fgRaw[1], fgRaw[2], fgRaw[3] * getCumulativeOpacity(ctrl)], bg);
    const fontSizePx = parseFloat(cs.fontSize) || 16;
    const rawWeight = cs.fontWeight;
    const fontWeight = rawWeight === 'bold' ? 700 : parseInt(rawWeight, 10) || 400;
    const required = fontSizePx >= 24 || (fontSizePx >= 18.66 && fontWeight >= 700) ? 3.0 : 4.5;
    const ratio = contrastRatio(fg, bg);
    if (ratio + 0.01 < required) {
      contrastFailures.push({
        selector: describeElement(ctrl),
        text: `<${ctrl.tagName.toLowerCase()}>`,
        ratio: Math.round(ratio * 100) / 100,
        required,
        fontSizePx: Math.round(fontSizePx * 10) / 10,
        fg: `rgb(${Math.round(fg[0])}, ${Math.round(fg[1])}, ${Math.round(fg[2])})`,
        bg: `rgb(${Math.round(bg[0])}, ${Math.round(bg[1])}, ${Math.round(bg[2])})`,
      });
    }
  }

  // 3. Accessibility Audit
  const a11yIssues = [];

  // 3a. Semantic <main> landmark
  const visibleMains = [...document.querySelectorAll('main')].filter((el) => !isElementHidden(el));
  if (visibleMains.length === 0) {
    a11yIssues.push('Missing visible semantic <main> landmark');
  }

  // 3b. Single visible <h1>
  const visibleH1s = [...document.querySelectorAll('h1')].filter((el) => !isElementHidden(el));
  if (visibleH1s.length !== 1) {
    a11yIssues.push(`Expected exactly 1 visible <h1>, found ${visibleH1s.length}`);
  }

  // 3c. Labeled form controls
  const formControls = document.querySelectorAll(
    'input:not([type="hidden"]):not([type="submit"]):not([type="button"]):not([type="reset"]), select, textarea',
  );
  for (const ctrl of formControls) {
    if (isElementHidden(ctrl)) continue;
    const hasLabelsProp = ctrl.labels && ctrl.labels.length > 0 && [...ctrl.labels].some((l) => l.textContent.trim().length > 0);
    const hasAriaLabel = (ctrl.getAttribute('aria-label') || '').trim().length > 0;
    let hasAriaLabelledBy = false;
    const labelledBy = (ctrl.getAttribute('aria-labelledby') || '').trim();
    if (labelledBy) {
      hasAriaLabelledBy = labelledBy
        .split(/\s+/)
        .some((id) => {
          const target = document.getElementById(id);
          return Boolean(target && target.textContent.trim().length > 0);
        });
    }
    if (!hasLabelsProp && !hasAriaLabel && !hasAriaLabelledBy) {
      a11yIssues.push(`Unlabeled form control: ${describeElement(ctrl)}`);
    }
  }

  // 3d. Accessible name on buttons
  for (const btn of document.querySelectorAll('button')) {
    if (isElementHidden(btn)) continue;
    const txt = (btn.textContent || '').trim();
    const al = (btn.getAttribute('aria-label') || '').trim();
    const alb = (btn.getAttribute('aria-labelledby') || '').trim();
    if (!txt && !al && !alb) {
      a11yIssues.push(`Button missing accessible name: ${describeElement(btn)}`);
    }
  }

  // 3e. Interactive target size >= 24x24px (WCAG 2.5.8)
  const interactiveSelector =
    'button, a[href], input:not([type="hidden"]), select, textarea, summary, [role="button"], [role="tab"], [role="menuitem"], [role="switch"], [role="checkbox"]';
  for (const el of document.querySelectorAll(interactiveSelector)) {
    if (isElementHidden(el)) continue;
    const rect = el.getBoundingClientRect();
    if (rect.width === 0 && rect.height === 0) continue;
    let effWidth = rect.width;
    let effHeight = rect.height;
    // For native checkboxes/radios paired with a clickable <label>, the combined hit area includes the label
    if (
      el.tagName === 'INPUT' &&
      (el.type === 'checkbox' || el.type === 'radio') &&
      el.labels &&
      el.labels.length > 0
    ) {
      for (const lbl of el.labels) {
        const lr = lbl.getBoundingClientRect();
        effWidth = Math.max(effWidth, lr.width);
        effHeight = Math.max(effHeight, lr.height);
      }
    }
    if (effWidth < 23.5 || effHeight < 23.5) {
      a11yIssues.push(
        `Interactive target below 24x24px (${Math.round(effWidth)}x${Math.round(effHeight)}px): ${describeElement(el)}`,
      );
    }
  }

  // 3f. No redundant role="dialog" or aria-modal on native <dialog>
  for (const dlg of document.querySelectorAll('dialog')) {
    if ((dlg.getAttribute('role') || '').toLowerCase() === 'dialog') {
      a11yIssues.push(`Redundant role="dialog" on native <dialog>: ${describeElement(dlg)}`);
    }
    if (dlg.hasAttribute('aria-modal')) {
      a11yIssues.push(`Redundant aria-modal on native <dialog>: ${describeElement(dlg)}`);
    }
  }

  // 3g. No positive tabindex
  for (const el of document.querySelectorAll('[tabindex]')) {
    const val = parseInt(el.getAttribute('tabindex') || '0', 10);
    if (Number.isFinite(val) && val > 0) {
      a11yIssues.push(`Positive tabindex="${val}" on ${describeElement(el)}`);
    }
  }

  // 4. Evidence-Backed Anti-Slop Checks
  const antiSlopIssues = [];

  // 4a. Placeholder / Lorem Ipsum copy
  const bodyText = (document.body.innerText || '').trim();
  const placeholderPatterns = [
    { name: 'Lorem ipsum placeholder', re: /\blorem\s+ipsum\b/i },
    { name: 'Lorem ipsum copy', re: /\bdolor\s+sit\s+amet\b/i },
    { name: 'Unfinished TODO/FIXME copy', re: /\b(?:TODO|FIXME)\s*:/ },
    { name: 'Bracketed placeholder token', re: /\[\s*(?:insert|placeholder|your\s+\w+\s+here)\b/i },
    { name: 'Explicit placeholder copy', re: /\bplaceholder\s+(?:text|copy|content)\b/i },
  ];
  for (const pat of placeholderPatterns) {
    if (pat.re.test(bodyText)) {
      antiSlopIssues.push(`Placeholder copy detected (${pat.name})`);
    }
  }

  // 4b. Decorative stacking (gradient-text + blur glass + glow combos)
  let pageHasGradientText = false;
  let pageHasBlurGlass = false;
  let pageHasGlow = false;

  function hasColoredGlowShadow(boxShadowStr) {
    if (!boxShadowStr || boxShadowStr === 'none') return false;
    // Split shadow clauses outside parentheses
    const clauses = [];
    let depth = 0;
    let cur = '';
    for (const ch of boxShadowStr) {
      if (ch === '(') depth += 1;
      else if (ch === ')') depth -= 1;
      if (ch === ',' && depth === 0) {
        clauses.push(cur.trim());
        cur = '';
      } else {
        cur += ch;
      }
    }
    if (cur.trim()) clauses.push(cur.trim());

    for (const clause of clauses) {
      const colorMatch = clause.match(/(?:rgba?|hsla?|oklch|color)\([^)]+\)/i);
      const color = colorMatch ? parseColor(colorMatch[0]) : [0, 0, 0, 1];
      const withoutColor = clause.replace(/(?:rgba?|hsla?|oklch|color)\([^)]+\)/gi, '').replace(/\binset\b/gi, '');
      const lengths = [...withoutColor.matchAll(/-?[\d.]+px/g)].map((m) => parseFloat(m[0]));
      // box-shadow lengths: offset-x, offset-y, blur-radius, spread-radius
      const blur = lengths.length >= 3 ? lengths[2] : 0;
      const spread = lengths.length >= 4 ? lengths[3] : 0;
      const chroma = Math.max(color[0], color[1], color[2]) - Math.min(color[0], color[1], color[2]);
      if (blur >= 18 && chroma >= 40 && color[3] >= 0.2) {
        return true;
      }
      if ((blur >= 24 || spread >= 6) && color[3] >= 0.35 && Math.max(color[0], color[1], color[2]) >= 120) {
        return true;
      }
    }
    return false;
  }

  const allElements = document.body.querySelectorAll('*');
  for (const el of allElements) {
    if (isElementHidden(el)) continue;
    const cs = getComputedStyle(el);

    const bgClip = `${cs.backgroundClip || ''},${cs.webkitBackgroundClip || ''}`;
    const hasTextClip = bgClip.split(',').some((s) => s.trim() === 'text');
    const hasGradBg = Boolean(cs.backgroundImage && cs.backgroundImage.includes('gradient('));
    const textFill = parseColor(cs.webkitTextFillColor || cs.color);
    const isGradientText = hasTextClip && hasGradBg && textFill[3] < 0.25;

    const bf = cs.backdropFilter || cs.webkitBackdropFilter || '';
    const isBlurGlass = /blur\(\s*[1-9]\d*(?:\.\d+)?px\s*\)/i.test(bf);

    const hasGlowShadow = hasColoredGlowShadow(cs.boxShadow);
    const hasGlowFilter =
      /blur\(\s*(?:2[4-9]|[3-9]\d|\d{3,})(?:\.\d+)?px\s*\)/i.test(cs.filter || '') ||
      /drop-shadow\([^)]*(?:1[6-9]|[2-9]\d)px/i.test(cs.filter || '');
    const isGlow = hasGlowShadow || hasGlowFilter;

    if (isGradientText) pageHasGradientText = true;
    if (isBlurGlass) pageHasBlurGlass = true;
    if (isGlow) pageHasGlow = true;

    const stacked = [
      isGradientText ? 'gradient-text' : null,
      isBlurGlass ? 'blur-glass' : null,
      isGlow ? 'glow' : null,
    ].filter(Boolean);
    if (stacked.length >= 2) {
      antiSlopIssues.push(`Decorative stacking (${stacked.join(' + ')}) on ${describeElement(el)}`);
    }
  }
  if (pageHasGradientText && pageHasBlurGlass && pageHasGlow) {
    antiSlopIssues.push('Page-level decorative stacking trifecta (gradient-text + blur-glass + glow)');
  }

  // 4c. Empty/broken <img> or <img> without alt
  for (const img of document.querySelectorAll('img')) {
    if (!img.hasAttribute('alt')) {
      antiSlopIssues.push(`<img> missing alt attribute: ${describeElement(img)}`);
    }
    if (!isElementHidden(img)) {
      const src = (img.getAttribute('src') || '').trim();
      if (!src) {
        antiSlopIssues.push(`<img> missing src attribute: ${describeElement(img)}`);
      } else if (!img.complete || img.naturalWidth === 0) {
        antiSlopIssues.push(`Broken <img> (naturalWidth=0): ${describeElement(img)}`);
      }
    }
  }

  // 4d. Broken / zero-size <svg>
  const drawableSvgSelector = 'path, circle, rect, line, polyline, polygon, ellipse, text, use, g';
  for (const svg of document.querySelectorAll('svg')) {
    if (isElementHidden(svg)) continue;
    const rect = svg.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) {
      antiSlopIssues.push(`Zero-size <svg> (${rect.width}x${rect.height}): ${describeElement(svg)}`);
    } else if (!svg.querySelector(drawableSvgSelector)) {
      antiSlopIssues.push(`Empty <svg> with no drawable geometry: ${describeElement(svg)}`);
    }
  }

  return {
    root_has_content: rootHasContent,
    responsive: {
      scrollWidth,
      innerWidth,
      overflow,
    },
    wcag: {
      text_nodes_checked: textNodesChecked,
      failures: contrastFailures.slice(0, 12),
      total_failures: contrastFailures.length,
    },
    a11y: {
      issues: a11yIssues.slice(0, 16),
      total_issues: a11yIssues.length,
    },
    anti_slop: {
      issues: antiSlopIssues.slice(0, 16),
      total_issues: antiSlopIssues.length,
    },
  };
}

async function waitForAssertion(checkFn, timeoutMs) {
  const deadline = performance.now() + timeoutMs;
  let lastError = null;
  while (true) {
    try {
      await checkFn();
      return;
    } catch (err) {
      lastError = err;
      if (performance.now() >= deadline) {
        throw lastError;
      }
      await new Promise((r) => setTimeout(r, 25));
    }
  }
}

async function runBehaviorChecks(page, steps, timeoutMs) {
  if (!Array.isArray(steps) || steps.length === 0) {
    return { passed: true, steps_passed: 0, steps_total: 0, error: '' };
  }
  const stepTimeout = Math.min(timeoutMs, 5000);
  const assertTimeout = Math.min(timeoutMs, 2500);
  let passedCount = 0;

  for (let i = 0; i < steps.length; i += 1) {
    const step = steps[i];
    const label = step.description || `${step.action}(${step.selector || step.key || ''})`;
    try {
      switch (step.action) {
        case 'assertVisible': {
          await page.locator(step.selector).first().waitFor({ state: 'visible', timeout: stepTimeout });
          break;
        }
        case 'assertHidden': {
          await page.locator(step.selector).first().waitFor({ state: 'hidden', timeout: stepTimeout });
          break;
        }
        case 'assertText': {
          await waitForAssertion(async () => {
            const loc = page.locator(step.selector).first();
            await loc.waitFor({ state: 'attached', timeout: 500 });
            const txt = ((await loc.textContent()) || '').trim();
            if (step.equals !== undefined && txt !== step.equals) {
              throw new Error(`Expected exact text "${step.equals}", got "${txt}"`);
            }
            if (step.contains !== undefined && !txt.includes(step.contains)) {
              throw new Error(`Expected text containing "${step.contains}", got "${txt}"`);
            }
            if (step.notContains !== undefined && txt.includes(step.notContains)) {
              throw new Error(`Expected text NOT containing "${step.notContains}", got "${txt}"`);
            }
            if (step.regex !== undefined && !new RegExp(step.regex, step.flags || '').test(txt)) {
              throw new Error(`Expected text matching /${step.regex}/, got "${txt}"`);
            }
          }, assertTimeout);
          break;
        }
        case 'assertCount': {
          await waitForAssertion(async () => {
            const count = await page.locator(step.selector).count();
            if (step.count !== undefined && count !== step.count) {
              throw new Error(`Expected count=${step.count} for "${step.selector}", got ${count}`);
            }
            if (step.min !== undefined && count < step.min) {
              throw new Error(`Expected count>=${step.min} for "${step.selector}", got ${count}`);
            }
            if (step.max !== undefined && count > step.max) {
              throw new Error(`Expected count<=${step.max} for "${step.selector}", got ${count}`);
            }
          }, assertTimeout);
          break;
        }
        case 'assertAttr': {
          await waitForAssertion(async () => {
            const loc = page.locator(step.selector).first();
            await loc.waitFor({ state: 'attached', timeout: 500 });
            const val = await loc.getAttribute(step.attr);
            if (step.absent) {
              if (val !== null) {
                throw new Error(`Expected attribute "${step.attr}" absent on "${step.selector}", got "${val}"`);
              }
            } else if (step.value !== undefined && val !== step.value) {
              throw new Error(`Expected ${step.attr}="${step.value}" on "${step.selector}", got "${val}"`);
            } else if (step.present && val === null) {
              throw new Error(`Expected attribute "${step.attr}" present on "${step.selector}"`);
            }
          }, assertTimeout);
          break;
        }
        case 'assertValue': {
          await waitForAssertion(async () => {
            const loc = page.locator(step.selector).first();
            const val = await loc.inputValue({ timeout: 500 });
            if (val !== step.value) {
              throw new Error(`Expected value "${step.value}" on "${step.selector}", got "${val}"`);
            }
          }, assertTimeout);
          break;
        }
        case 'assertFocused': {
          await waitForAssertion(async () => {
            const isFocused = await page
              .locator(step.selector)
              .first()
              .evaluate((el) => document.activeElement === el);
            if (!isFocused) {
              const activeDesc = await page.evaluate(() => {
                const a = document.activeElement;
                return a ? `${a.tagName.toLowerCase()}${a.id ? '#' + a.id : ''}` : 'none';
              });
              throw new Error(`Expected "${step.selector}" to be focused, activeElement is "${activeDesc}"`);
            }
          }, assertTimeout);
          break;
        }
        case 'click': {
          await page.locator(step.selector).first().click({ timeout: stepTimeout });
          break;
        }
        case 'fill': {
          await page.locator(step.selector).first().fill(String(step.value ?? ''), { timeout: stepTimeout });
          break;
        }
        case 'selectOption': {
          await page.locator(step.selector).first().selectOption(String(step.value ?? ''), { timeout: stepTimeout });
          break;
        }
        case 'check': {
          await page.locator(step.selector).first().check({ timeout: stepTimeout });
          break;
        }
        case 'uncheck': {
          await page.locator(step.selector).first().uncheck({ timeout: stepTimeout });
          break;
        }
        case 'focus': {
          await page.locator(step.selector).first().focus({ timeout: stepTimeout });
          break;
        }
        case 'press': {
          if (step.selector) {
            await page.locator(step.selector).first().press(step.key, { timeout: stepTimeout });
          } else {
            await page.keyboard.press(step.key);
          }
          break;
        }
        case 'waitForSelector': {
          await page.locator(step.selector).first().waitFor({
            state: step.state || 'visible',
            timeout: stepTimeout,
          });
          break;
        }
        case 'evalAssert': {
          await waitForAssertion(async () => {
            const ok = await page.evaluate(
              (expr) => Boolean(new Function(`return (${expr});`)()),
              step.expression,
            );
            if (!ok) {
              throw new Error(`Predicate failed: ${step.expression}`);
            }
          }, assertTimeout);
          break;
        }
        default:
          throw new Error(`Unknown behavior check action: ${step.action}`);
      }
      passedCount += 1;
    } catch (err) {
      return {
        passed: false,
        steps_passed: passedCount,
        steps_total: steps.length,
        failed_step_index: i,
        failed_step: label,
        error: err instanceof Error ? err.message : String(err),
      };
    }
  }

  return {
    passed: true,
    steps_passed: passedCount,
    steps_total: steps.length,
    error: '',
  };
}

function attachRuntimeMonitors(page, bucket) {
  page.on('console', (msg) => {
    if (msg.type() === 'error') {
      bucket.console_errors.push(msg.text());
    }
  });
  page.on('pageerror', (err) => {
    bucket.page_errors.push(err instanceof Error ? err.message : String(err));
  });
  page.on('requestfailed', (req) => {
    const url = req.url();
    if (url.endsWith('/favicon.ico')) return;
    bucket.failed_requests.push(`${req.method()} ${url}: ${req.failure()?.errorText || 'failed'}`);
  });
  page.on('response', (res) => {
    if (res.status() >= 400 && !res.url().endsWith('/favicon.ico')) {
      bucket.failed_requests.push(`HTTP ${res.status()} ${res.url()}`);
    }
  });
}

async function verifySingleCandidate(spec, sharedBrowser, tsLibCache) {
  const totalStart = performance.now();
  const taskId = spec.task_id || 'unnamed_task';
  const timeoutMs = spec.timeout_ms || 15000;
  let workDir = null;
  let serverObj = null;

  try {
    workDir = createWorkspace(spec.app_tsx, spec.styles_css);

    // 1. Strict TypeScript check
    const tc = runTypecheck(workDir, tsLibCache);
    if (!tc.ok) {
      const shaped_reward = computeShapedReward({
        typecheck_ok: false,
        build_ok: false,
        runtime_clean: false,
        responsive_clean: false,
        wcag_contrast_clean: false,
        a11y_clean: false,
        anti_slop_clean: false,
        behavior_passed: false,
      });
      return {
        task_id: taskId,
        typecheck_ok: false,
        build_ok: false,
        runtime_clean: false,
        responsive_clean: false,
        wcag_contrast_clean: false,
        a11y_clean: false,
        anti_slop_clean: false,
        behavior_passed: false,
        shaped_reward,
        failure_mode: 'typecheck_error',
        typecheck_errors: tc.errors.slice(0, 12),
        build_error: '',
        runtime_errors: [],
        responsive_report: {},
        wcag_failures: [],
        a11y_issues: [],
        anti_slop_issues: [],
        behavior_report: { passed: false, steps_passed: 0, steps_total: (spec.behavior_checks || []).length, error: 'skipped due to typecheck error' },
        timings_ms: {
          typecheck: tc.elapsed_ms,
          build: 0,
          browser: 0,
          total: Math.round(performance.now() - totalStart),
        },
      };
    }

    // 2. Real Vite production build
    const vb = await runViteBuild(workDir);
    if (!vb.ok) {
      const shaped_reward = computeShapedReward({
        typecheck_ok: true,
        build_ok: false,
        runtime_clean: false,
        responsive_clean: false,
        wcag_contrast_clean: false,
        a11y_clean: false,
        anti_slop_clean: false,
        behavior_passed: false,
      });
      return {
        task_id: taskId,
        typecheck_ok: true,
        build_ok: false,
        runtime_clean: false,
        responsive_clean: false,
        wcag_contrast_clean: false,
        a11y_clean: false,
        anti_slop_clean: false,
        behavior_passed: false,
        shaped_reward,
        failure_mode: 'build_error',
        typecheck_errors: [],
        build_error: vb.error,
        runtime_errors: [],
        responsive_report: {},
        wcag_failures: [],
        a11y_issues: [],
        anti_slop_issues: [],
        behavior_report: { passed: false, steps_passed: 0, steps_total: (spec.behavior_checks || []).length, error: 'skipped due to build error' },
        timings_ms: {
          typecheck: tc.elapsed_ms,
          build: vb.elapsed_ms,
          browser: 0,
          total: Math.round(performance.now() - totalStart),
        },
      };
    }

    // 3. Serve dist/ + headless Chrome Playwright across Desktop (1440x900) and Mobile (390x844)
    const browserStart = performance.now();
    serverObj = await startDistServer(path.join(workDir, 'dist'));

    const runtimeBucket = {
      console_errors: [],
      page_errors: [],
      failed_requests: [],
    };

    // Desktop pass + Behavioral interaction checks
    const desktopCtx = await sharedBrowser.newContext({
      viewport: { width: 1440, height: 900 },
      colorScheme: 'light',
    });
    const desktopPage = await desktopCtx.newPage();
    attachRuntimeMonitors(desktopPage, runtimeBucket);
    await desktopPage.goto(serverObj.url, { waitUntil: 'networkidle', timeout: timeoutMs });
    await desktopPage.waitForTimeout(40);
    const desktopAudit = await desktopPage.evaluate(runDomAuditInPage);

    let behaviorReport = { passed: false, steps_passed: 0, steps_total: (spec.behavior_checks || []).length, error: '' };
    if (desktopAudit.root_has_content && runtimeBucket.page_errors.length === 0) {
      behaviorReport = await runBehaviorChecks(desktopPage, spec.behavior_checks || [], timeoutMs);
    } else {
      behaviorReport.error = 'Skipped behavior checks due to initial page crash or empty root';
    }
    await desktopCtx.close();

    // Mobile pass (390x844)
    const mobileCtx = await sharedBrowser.newContext({
      viewport: { width: 390, height: 844 },
      hasTouch: true,
      colorScheme: 'light',
    });
    const mobilePage = await mobileCtx.newPage();
    attachRuntimeMonitors(mobilePage, runtimeBucket);
    await mobilePage.goto(serverObj.url, { waitUntil: 'networkidle', timeout: timeoutMs });
    await mobilePage.waitForTimeout(40);
    const mobileAudit = await mobilePage.evaluate(runDomAuditInPage);
    await mobileCtx.close();

    const browserMs = Math.round(performance.now() - browserStart);

    const allRuntimeErrors = [
      ...runtimeBucket.page_errors.map((e) => `pageerror: ${e}`),
      ...runtimeBucket.console_errors.map((e) => `console.error: ${e}`),
      ...runtimeBucket.failed_requests.map((e) => `request: ${e}`),
    ];
    if (!desktopAudit.root_has_content || !mobileAudit.root_has_content) {
      allRuntimeErrors.push('Rendered #root is empty');
    }

    const runtime_clean = allRuntimeErrors.length === 0;
    const responsive_clean = !desktopAudit.responsive.overflow && !mobileAudit.responsive.overflow;
    const wcag_contrast_clean =
      desktopAudit.wcag.total_failures === 0 && mobileAudit.wcag.total_failures === 0;
    const a11y_clean =
      desktopAudit.a11y.total_issues === 0 && mobileAudit.a11y.total_issues === 0;
    const anti_slop_clean =
      desktopAudit.anti_slop.total_issues === 0 && mobileAudit.anti_slop.total_issues === 0;
    const behavior_passed = runtime_clean && behaviorReport.passed;

    const shaped_reward = computeShapedReward({
      typecheck_ok: true,
      build_ok: true,
      runtime_clean,
      responsive_clean,
      wcag_contrast_clean,
      a11y_clean,
      anti_slop_clean,
      behavior_passed,
    });

    const wcagFailures = [
      ...desktopAudit.wcag.failures.map((f) => ({ viewport: 'desktop', ...f })),
      ...mobileAudit.wcag.failures.map((f) => ({ viewport: 'mobile', ...f })),
    ].slice(0, 12);

    const a11yIssues = [
      ...desktopAudit.a11y.issues.map((i) => `[desktop] ${i}`),
      ...mobileAudit.a11y.issues.map((i) => `[mobile] ${i}`),
    ].slice(0, 16);

    const antiSlopIssues = [
      ...new Set([
        ...desktopAudit.anti_slop.issues,
        ...mobileAudit.anti_slop.issues,
      ]),
    ].slice(0, 16);

    let failure_mode = 'pass';
    if (!runtime_clean) failure_mode = 'runtime_error';
    else if (!behavior_passed) failure_mode = 'behavior_fail';
    else if (!responsive_clean) failure_mode = 'responsive_overflow';
    else if (!wcag_contrast_clean) failure_mode = 'wcag_contrast_fail';
    else if (!a11y_clean) failure_mode = 'a11y_fail';
    else if (!anti_slop_clean) failure_mode = 'anti_slop_fail';

    return {
      task_id: taskId,
      typecheck_ok: true,
      build_ok: true,
      runtime_clean,
      responsive_clean,
      wcag_contrast_clean,
      a11y_clean,
      anti_slop_clean,
      behavior_passed,
      shaped_reward,
      failure_mode,
      typecheck_errors: [],
      build_error: '',
      runtime_errors: allRuntimeErrors.slice(0, 12),
      responsive_report: {
        desktop: desktopAudit.responsive,
        mobile: mobileAudit.responsive,
      },
      wcag_failures: wcagFailures,
      a11y_issues: a11yIssues,
      anti_slop_issues: antiSlopIssues,
      behavior_report: behaviorReport,
      timings_ms: {
        typecheck: tc.elapsed_ms,
        build: vb.elapsed_ms,
        browser: browserMs,
        total: Math.round(performance.now() - totalStart),
      },
    };
  } finally {
    await stopServer(serverObj?.server);
    cleanupWorkspace(workDir);
  }
}

async function readStdin() {
  const chunks = [];
  for await (const chunk of process.stdin) {
    chunks.push(chunk);
  }
  return Buffer.concat(chunks).toString('utf8');
}

async function main() {
  const args = process.argv.slice(2);
  let inputPath = null;
  let batchPath = null;

  for (let i = 0; i < args.length; i += 1) {
    if (args[i] === '--input' && args[i + 1]) {
      inputPath = args[i + 1];
      i += 1;
    } else if (args[i] === '--batch' && args[i + 1]) {
      batchPath = args[i + 1];
      i += 1;
    }
  }

  let payload;
  let isBatch = false;
  if (batchPath) {
    isBatch = true;
    payload = JSON.parse(fs.readFileSync(batchPath, 'utf8'));
  } else if (inputPath) {
    payload = JSON.parse(fs.readFileSync(inputPath, 'utf8'));
  } else {
    const raw = await readStdin();
    payload = JSON.parse(raw);
    isBatch = Array.isArray(payload.items);
  }

  const chromePath = payload.chrome_path || DEFAULT_CHROME_PATH;
  if (!fs.existsSync(chromePath)) {
    throw new Error(`Chrome executable not found at: ${chromePath}`);
  }

  const tsLibCache = new Map();
  let browser = null;

  try {
    browser = await chromium.launch({
      executablePath: chromePath,
      headless: true,
      args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage'],
    });

    if (isBatch) {
      const items = payload.items || [];
      const results = [];
      for (const item of items) {
        const merged = {
          timeout_ms: payload.timeout_ms || 15000,
          ...item,
        };
        results.push(await verifySingleCandidate(merged, browser, tsLibCache));
      }
      process.stdout.write(JSON.stringify(results));
    } else {
      const result = await verifySingleCandidate(payload, browser, tsLibCache);
      process.stdout.write(JSON.stringify(result));
    }
  } finally {
    if (browser) {
      await browser.close();
    }
  }
}

main().catch((err) => {
  process.stderr.write(`${err instanceof Error ? err.stack || err.message : String(err)}\n`);
  process.exit(1);
});
