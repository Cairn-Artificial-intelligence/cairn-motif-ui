"""Tasks 7-12 (dashboards, navigation, telemetry) for the Cairn Motif-UI benchmark suite."""

from __future__ import annotations

from motif_ui._tasks_part1 import BASE_TOKENS_CSS

TASKS_PART_2: list[dict] = [
    # ------------------------------------------------------------------
    # 7. Live GPU & Inference Metric Telemetry Cards (dashboards)
    # ------------------------------------------------------------------
    {
        "task_id": "live_telemetry_cards",
        "title": "Live GPU & Inference Metric Telemetry Cards",
        "category": "dashboards",
        "prompt": (
            "Build a Live GPU & Inference Metric Telemetry Dashboard in React + TypeScript.\n"
            "Requirements:\n"
            "- Semantic `<main>` with a single `<h1>` ('Inference Node Telemetry').\n"
            "- Time window selector buttons (`15m`, `1h`, `24h`) with `data-testid='range-15m'`, `data-testid='range-1h'`, `data-testid='range-24h'` and `aria-pressed` (default `1h`).\n"
            "- A 'Refresh telemetry' button (`data-testid='refresh-btn'`) that increments the sample counter and refreshes KPI numbers deterministically.\n"
            "- Render 4 KPI metric cards (`data-testid='kpi-card'`) in a responsive auto-fit grid with `tabular-nums`, inline non-zero `<svg aria-hidden='true'>` sparklines, and a `role='status'` summary (`data-testid='telemetry-status'`).\n"
            "- Switching ranges updates the Throughput card (`data-testid='kpi-throughput'`) and active `aria-pressed` state."
        ),
        "behavior_checks": [
            {"action": "assertCount", "selector": "[data-testid='kpi-card']", "count": 4},
            {"action": "assertAttr", "selector": "[data-testid='range-1h']", "attr": "aria-pressed", "value": "true"},
            {"action": "assertText", "selector": "[data-testid='kpi-throughput']", "contains": "64.2"},
            {"action": "click", "selector": "[data-testid='range-24h']"},
            {"action": "assertAttr", "selector": "[data-testid='range-24h']", "attr": "aria-pressed", "value": "true"},
            {"action": "assertAttr", "selector": "[data-testid='range-1h']", "attr": "aria-pressed", "value": "false"},
            {"action": "assertText", "selector": "[data-testid='kpi-throughput']", "contains": "59.8"},
            {"action": "click", "selector": "[data-testid='refresh-btn']"},
            {"action": "assertText", "selector": "[data-testid='telemetry-status']", "contains": "Sample #2"},
        ],
        "reference_tsx": """\
import { useState } from 'react';

type TimeRange = '15m' | '1h' | '24h';

interface RangeSnapshot {
  throughput: number;
  p95Ms: number;
  vramMib: number;
  passRate: number;
  spark: string;
}

const SNAPSHOTS: Record<TimeRange, RangeSnapshot> = {
  '15m': { throughput: 67.4, p95Ms: 412, vramMib: 2896, passRate: 91.7, spark: '0,24 24,20 48,18 72,14 96,11 120,8' },
  '1h': { throughput: 64.2, p95Ms: 438, vramMib: 2912, passRate: 88.9, spark: '0,22 24,18 48,19 72,15 96,13 120,12' },
  '24h': { throughput: 59.8, p95Ms: 465, vramMib: 3014, passRate: 86.4, spark: '0,26 24,22 48,20 72,19 96,16 120,14' },
};

export default function App() {
  const [range, setRange] = useState<TimeRange>('1h');
  const [sampleNum, setSampleNum] = useState<number>(1);

  const base = SNAPSHOTS[range];
  const jitter = (sampleNum - 1) * 0.3;
  const cards = [
    {
      id: 'throughput',
      label: 'Decode Throughput',
      value: `${(base.throughput + jitter).toFixed(1)} tok/s`,
      delta: '+4.2% vs baseline',
      testId: 'kpi-throughput',
    },
    {
      id: 'latency',
      label: 'P95 Verification Latency',
      value: `${base.p95Ms} ms`,
      delta: 'Target < 500 ms',
      testId: 'kpi-latency',
    },
    {
      id: 'vram',
      label: 'Peak Dedicated VRAM',
      value: `${base.vramMib} MiB`,
      delta: '0.0 MiB shared spillover',
      testId: 'kpi-vram',
    },
    {
      id: 'pass',
      label: 'Verifier Pass Rate',
      value: `${base.passRate.toFixed(1)}%`,
      delta: '12-task benchmark suite',
      testId: 'kpi-pass',
    },
  ];

  return (
    <main>
      <h1>Inference Node Telemetry</h1>
      <p className="lead">
        Real-time decode throughput, VRAM headroom, and headless Chrome verifier status.
      </p>

      <div className="controls-bar">
        <div className="range-group" role="group" aria-label="Time window">
          {(['15m', '1h', '24h'] as TimeRange[]).map((win) => (
            <button
              key={win}
              type="button"
              data-testid={`range-${win}`}
              aria-pressed={range === win}
              className={range === win ? 'primary' : ''}
              onClick={() => setRange(win)}
            >
              {win}
            </button>
          ))}
        </div>

        <button
          type="button"
          data-testid="refresh-btn"
          onClick={() => setSampleNum((n) => n + 1)}
        >
          Refresh telemetry
        </button>
      </div>

      <p role="status" className="status-text" data-testid="telemetry-status">
        Window: {range} · Sample #{sampleNum}
      </p>

      <section className="kpi-grid" aria-label="Key telemetry metrics">
        {cards.map((card) => (
          <article key={card.id} className="kpi-card" data-testid="kpi-card">
            <h2 className="kpi-label">{card.label}</h2>
            <p className="kpi-value num" data-testid={card.testId}>
              {card.value}
            </p>
            <svg
              className="sparkline"
              viewBox="0 0 120 32"
              width="120"
              height="32"
              aria-hidden="true"
            >
              <polyline
                fill="none"
                stroke="currentColor"
                strokeWidth="2.5"
                points={base.spark}
              />
            </svg>
            <p className="kpi-delta">{card.delta}</p>
          </article>
        ))}
      </section>
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.controls-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  margin-block-end: 0.75rem;
}

.range-group {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.status-text {
  margin: 0 0 1rem;
  color: var(--text-muted);
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 14rem), 1fr));
  gap: 1rem;
}

.kpi-card {
  padding: 1.15rem;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.kpi-label {
  margin: 0;
  font-size: 0.9375rem;
  color: var(--text-muted);
  font-weight: 600;
}

.kpi-value {
  margin: 0;
  font-size: 1.5rem;
  font-weight: 700;
}

.sparkline {
  display: block;
  inline-size: 100%;
  max-inline-size: 10rem;
  block-size: 2rem;
  color: var(--accent);
}

.kpi-delta {
  margin: 0;
  font-size: 0.875rem;
  color: var(--text-muted);
}
""",
    },
    # ------------------------------------------------------------------
    # 8. Empty / Error / Retry Async State View (dashboards)
    # ------------------------------------------------------------------
    {
        "task_id": "empty_error_retry_view",
        "title": "Empty / Error / Retry Async State View",
        "category": "dashboards",
        "prompt": (
            "Build an Async Dataset Catalog view with deterministic Error, Ready, and Empty states in React + TypeScript.\n"
            "Requirements:\n"
            "- Semantic `<main>` with a single `<h1>` ('Evaluation Artifact Catalog').\n"
            "- Start in an explicit transient connection error state showing a `role='alert'` banner (`data-testid='error-banner'`) and a 'Retry connection' button (`data-testid='retry-btn'`).\n"
            "- Clicking 'Retry connection' transitions to the ready state displaying 3 dataset artifacts (`data-testid='artifact-row'`), plus a 'Clear items' button (`data-testid='clear-btn'`).\n"
            "- Clicking 'Clear items' transitions to the empty state (`data-testid='empty-state'`) with a 'Restore defaults' button (`data-testid='restore-btn'`).\n"
            "- Clicking 'Restore defaults' restores the 3 artifacts and announces state changes in `role='status'`."
        ),
        "behavior_checks": [
            {"action": "assertVisible", "selector": "[data-testid='error-banner']"},
            {"action": "click", "selector": "[data-testid='retry-btn']"},
            {"action": "assertHidden", "selector": "[data-testid='error-banner']"},
            {"action": "assertCount", "selector": "[data-testid='artifact-row']", "count": 3},
            {"action": "click", "selector": "[data-testid='clear-btn']"},
            {"action": "assertVisible", "selector": "[data-testid='empty-state']"},
            {"action": "assertCount", "selector": "[data-testid='artifact-row']", "count": 0},
            {"action": "click", "selector": "[data-testid='restore-btn']"},
            {"action": "assertCount", "selector": "[data-testid='artifact-row']", "count": 3},
        ],
        "reference_tsx": """\
import { useState } from 'react';

type ViewState = 'error' | 'ready' | 'empty';

interface Artifact {
  id: string;
  name: string;
  rows: number;
  license: string;
}

const DEFAULT_ARTIFACTS: Artifact[] = [
  { id: 'art-1', name: 'cairn-ui-tables-v1', rows: 420, license: 'Apache-2.0' },
  { id: 'art-2', name: 'cairn-ui-dialogs-v1', rows: 310, license: 'Apache-2.0' },
  { id: 'art-3', name: 'cairn-ui-forms-v1', rows: 540, license: 'Apache-2.0' },
];

export default function App() {
  const [view, setView] = useState<ViewState>('error');
  const [items, setItems] = useState<Artifact[]>([]);
  const [announcement, setAnnouncement] = useState('Connection error encountered.');

  function handleRetry() {
    setItems(DEFAULT_ARTIFACTS);
    setView('ready');
    setAnnouncement('Loaded 3 evaluation artifact suites.');
  }

  function handleClear() {
    setItems([]);
    setView('empty');
    setAnnouncement('Catalog cleared. Zero items visible.');
  }

  function handleRestore() {
    setItems(DEFAULT_ARTIFACTS);
    setView('ready');
    setAnnouncement('Restored 3 default artifact suites.');
  }

  return (
    <main>
      <h1>Evaluation Artifact Catalog</h1>
      <p className="lead">
        Resilient state handling for offline registries, transient failures, and empty catalogs.
      </p>

      <p role="status" className="sr-only">
        {announcement}
      </p>

      {view === 'error' && (
        <section
          role="alert"
          className="state-panel error-panel"
          data-testid="error-banner"
        >
          <h2>Artifact registry unreachable</h2>
          <p>
            Local metadata daemon returned HTTP 503 while loading benchmark manifests.
            Retry the connection to fetch cached snapshots.
          </p>
          <button
            type="button"
            className="primary"
            data-testid="retry-btn"
            onClick={handleRetry}
          >
            Retry connection
          </button>
        </section>
      )}

      {view === 'empty' && (
        <section className="state-panel" data-testid="empty-state">
          <h2>No artifact suites selected</h2>
          <p>
            The active catalog filter is empty. Restore the default Apache-2.0 evaluation sets to continue.
          </p>
          <button
            type="button"
            className="primary"
            data-testid="restore-btn"
            onClick={handleRestore}
          >
            Restore defaults
          </button>
        </section>
      )}

      {view === 'ready' && (
        <section className="ready-panel" aria-labelledby="ready-heading">
          <div className="ready-header">
            <h2 id="ready-heading">Available Suites ({items.length})</h2>
            <button type="button" data-testid="clear-btn" onClick={handleClear}>
              Clear items
            </button>
          </div>
          <ul className="artifact-list">
            {items.map((art) => (
              <li key={art.id} className="artifact-row" data-testid="artifact-row">
                <strong>{art.name}</strong>
                <span className="artifact-meta num">
                  {art.rows} tasks · {art.license}
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.state-panel,
.ready-panel {
  padding: 1.5rem;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
}

.error-panel {
  border-color: var(--danger);
  background-color: var(--danger-bg);
}

.error-panel h2 {
  color: var(--danger);
}

.state-panel h2,
.ready-panel h2 {
  margin: 0 0 0.5rem;
  font-size: 1.2rem;
}

.ready-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  margin-block-end: 1rem;
}

.artifact-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.65rem;
}

.artifact-row {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.85rem 1rem;
  background-color: var(--bg-subtle);
  border: 1px solid var(--border);
  border-radius: 0.375rem;
}

.artifact-meta {
  color: var(--text-muted);
}
""",
    },
    # ------------------------------------------------------------------
    # 9. Keyboard-Navigable Accessible Tab Panel (navigation)
    # ------------------------------------------------------------------
    {
        "task_id": "keyboard_tab_panel",
        "title": "Keyboard-Navigable Accessible Tab Panel",
        "category": "navigation",
        "prompt": (
            "Build a Keyboard-Navigable WAI-ARIA Tab Panel for model release documentation in React + TypeScript.\n"
            "Requirements:\n"
            "- Semantic `<main>` with a single `<h1>` ('Motif-UI Model Card').\n"
            "- A single-row scrollable `role='tablist'` (`aria-label='Model sections'`) with 3 `<button type='button' role='tab'>` items: "
            "Overview (`data-testid='tab-overview'`), Benchmarks (`data-testid='tab-benchmarks'`), Deployment (`data-testid='tab-deployment'`).\n"
            "- Use `aria-selected`, roving `tabIndex` (`0` on selected tab, `-1` on others), non-color-only selected indicator (`::after` border underline), and `role='tabpanel'` linked via `aria-labelledby` with `hidden` on inactive panels (`data-testid='panel-overview'`, `data-testid='panel-benchmarks'`, `data-testid='panel-deployment'`).\n"
            "- Support `ArrowRight`, `ArrowLeft`, `Home`, and `End` keys with selection-follows-focus and programmatic focus transfer."
        ),
        "behavior_checks": [
            {"action": "assertAttr", "selector": "[data-testid='tab-overview']", "attr": "aria-selected", "value": "true"},
            {"action": "assertVisible", "selector": "[data-testid='panel-overview']"},
            {"action": "assertHidden", "selector": "[data-testid='panel-benchmarks']"},
            {"action": "focus", "selector": "[data-testid='tab-overview']"},
            {"action": "press", "key": "ArrowRight"},
            {"action": "assertAttr", "selector": "[data-testid='tab-benchmarks']", "attr": "aria-selected", "value": "true"},
            {"action": "assertFocused", "selector": "[data-testid='tab-benchmarks']"},
            {"action": "assertVisible", "selector": "[data-testid='panel-benchmarks']"},
            {"action": "assertHidden", "selector": "[data-testid='panel-overview']"},
            {"action": "press", "key": "End"},
            {"action": "assertAttr", "selector": "[data-testid='tab-deployment']", "attr": "aria-selected", "value": "true"},
            {"action": "assertVisible", "selector": "[data-testid='panel-deployment']"},
            {"action": "press", "key": "Home"},
            {"action": "assertAttr", "selector": "[data-testid='tab-overview']", "attr": "aria-selected", "value": "true"},
            {"action": "assertVisible", "selector": "[data-testid='panel-overview']"},
        ],
        "reference_tsx": """\
import { KeyboardEvent, useRef, useState } from 'react';

interface TabSpec {
  id: 'overview' | 'benchmarks' | 'deployment';
  label: string;
  heading: string;
  body: string;
  metrics: string[];
}

const TABS: TabSpec[] = [
  {
    id: 'overview',
    label: 'Overview',
    heading: 'Architecture & License',
    body: 'Motif-UI targets compact 2B-4B open-weights multimodal models trained with compiler and browser verification.',
    metrics: ['Base candidates: Qwen3.5-4B, Gemma-4-E2B, Gemma-4-E4B', 'License: Apache-2.0'],
  },
  {
    id: 'benchmarks',
    label: 'Benchmarks',
    heading: 'Browser Verification Dimensions',
    body: 'Every task runs strict TypeScript compilation, real Vite bundling, and headless Chrome Desktop + Mobile audits.',
    metrics: ['12 tasks across 6 UI categories', 'WCAG 2.1 AA contrast & anti-slop enforcement'],
  },
  {
    id: 'deployment',
    label: 'Deployment',
    heading: 'Consumer 4 GB VRAM Runtime',
    body: 'Serve quantized GGUF checkpoints locally via llama-server with zero Windows shared GPU spillover.',
    metrics: ['Q4_K_M: 1.80-2.40 GiB', 'Q6_K: 2.36-3.10 GiB'],
  },
];

export default function App() {
  const [activeIndex, setActiveIndex] = useState(0);
  const tabRefs = useRef<Array<HTMLButtonElement | null>>([]);

  function activate(index: number) {
    const next = (index + TABS.length) % TABS.length;
    setActiveIndex(next);
    tabRefs.current[next]?.focus();
  }

  function handleKeyDown(e: KeyboardEvent<HTMLButtonElement>, idx: number) {
    if (e.key === 'ArrowRight') {
      e.preventDefault();
      activate(idx + 1);
    } else if (e.key === 'ArrowLeft') {
      e.preventDefault();
      activate(idx - 1);
    } else if (e.key === 'Home') {
      e.preventDefault();
      activate(0);
    } else if (e.key === 'End') {
      e.preventDefault();
      activate(TABS.length - 1);
    }
  }

  return (
    <main>
      <h1>Motif-UI Model Card</h1>
      <p className="lead">
        Navigate sections with click or ArrowRight, ArrowLeft, Home, and End keys.
      </p>

      <div className="tabs-shell">
        <div role="tablist" aria-label="Model sections" className="tablist">
          {TABS.map((tab, idx) => {
            const selected = idx === activeIndex;
            return (
              <button
                key={tab.id}
                ref={(el) => {
                  tabRefs.current[idx] = el;
                }}
                id={`tab-${tab.id}`}
                type="button"
                role="tab"
                data-testid={`tab-${tab.id}`}
                aria-selected={selected}
                tabIndex={selected ? 0 : -1}
                className="tab-btn"
                onClick={() => setActiveIndex(idx)}
                onKeyDown={(e) => handleKeyDown(e, idx)}
              >
                {tab.label}
              </button>
            );
          })}
        </div>

        {TABS.map((tab, idx) => {
          const selected = idx === activeIndex;
          return (
            <div
              key={tab.id}
              role="tabpanel"
              aria-labelledby={`tab-${tab.id}`}
              data-testid={`panel-${tab.id}`}
              hidden={!selected}
              tabIndex={selected ? 0 : undefined}
            >
              <div className="panel-body">
                <h2>{tab.heading}</h2>
                <p>{tab.body}</p>
                <ul>
                  {tab.metrics.map((m) => (
                    <li key={m}>{m}</li>
                  ))}
                </ul>
              </div>
            </div>
          );
        })}
      </div>
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.tabs-shell {
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
  overflow: hidden;
}

.tablist {
  display: flex;
  overflow-x: auto;
  border-block-end: 1px solid var(--border);
  background-color: var(--bg-subtle);
}

.tab-btn {
  position: relative;
  flex: none;
  border: 0;
  border-radius: 0;
  background-color: transparent;
  padding: 0.75rem 1.25rem;
  min-block-size: 2.75rem;
  color: var(--text-muted);
  font-weight: 600;
}

.tab-btn[aria-selected='true'] {
  color: var(--accent);
}

.tab-btn[aria-selected='true']::after {
  content: "";
  position: absolute;
  inset: auto 0 0 0;
  border-block-end: 3px solid var(--accent);
}

.panel-body {
  padding: 1.25rem;
}

.panel-body h2 {
  margin: 0 0 0.5rem;
  font-size: 1.2rem;
}

.panel-body ul {
  margin: 0.75rem 0 0;
  padding-inline-start: 1.25rem;
}
""",
    },
    # ------------------------------------------------------------------
    # 10. Command Search & Category Filter Palette (navigation)
    # ------------------------------------------------------------------
    {
        "task_id": "command_search_filter",
        "title": "Command Search & Category Filter Palette",
        "category": "navigation",
        "prompt": (
            "Build a Command Search & Category Filter Palette in React + TypeScript.\n"
            "Requirements:\n"
            "- Semantic `<main>` with a single `<h1>` ('Cairn Command Index').\n"
            "- Wrap the search controls in a `<search>` landmark containing a `<label htmlFor='cmd-search'>` and `<input id='cmd-search' type='search' data-testid='cmd-search'>`, plus a 'Clear search' button (`data-testid='clear-search'`).\n"
            "- Category filter buttons (`All`, `Models`, `Datasets`, `Verifiers`) with `data-testid='cat-<lowercase>'` and `aria-pressed`.\n"
            "- Provide 8 commands across those categories (with exactly 2 matching 'gguf' and 2 in 'Verifiers'). Render each visible item as a `<button type='button' data-testid='cmd-item'>`.\n"
            "- Clicking an item displays its CLI invocation inside `[data-testid='cmd-preview']`, and `<p role='status' data-testid='cmd-count'>` reports the visible count."
        ),
        "behavior_checks": [
            {"action": "assertCount", "selector": "[data-testid='cmd-item']", "count": 8},
            {"action": "fill", "selector": "[data-testid='cmd-search']", "value": "gguf"},
            {"action": "assertCount", "selector": "[data-testid='cmd-item']", "count": 2},
            {"action": "assertText", "selector": "[data-testid='cmd-count']", "contains": "2"},
            {"action": "click", "selector": "[data-testid='clear-search']"},
            {"action": "assertCount", "selector": "[data-testid='cmd-item']", "count": 8},
            {"action": "click", "selector": "[data-testid='cat-verifiers']"},
            {"action": "assertCount", "selector": "[data-testid='cmd-item']", "count": 2},
            {"action": "click", "selector": "[data-testid='cmd-item']"},
            {"action": "assertText", "selector": "[data-testid='cmd-preview']", "contains": "verify"},
        ],
        "reference_tsx": """\
import { useMemo, useState } from 'react';

type Category = 'All' | 'Models' | 'Datasets' | 'Verifiers';

interface CommandEntry {
  id: string;
  title: string;
  category: Exclude<Category, 'All'>;
  cli: string;
}

const COMMANDS: CommandEntry[] = [
  { id: 'c1', title: 'Export Q6_K GGUF bundle', category: 'Models', cli: 'python scripts/export_gguf.py --quant Q6_K' },
  { id: 'c2', title: 'Quantize Q4_K_M GGUF weights', category: 'Models', cli: 'llama-quantize fp16.gguf q4_k_m.gguf Q4_K_M' },
  { id: 'c3', title: 'Run llama-server 4GB profile', category: 'Models', cli: 'llama-server --hf-repo CairnLab/Motif-UI-4B -c 8192' },
  { id: 'c4', title: 'Inspect Strandset UI manifest', category: 'Datasets', cli: 'python scripts/inspect_manifest.py --split dev' },
  { id: 'c5', title: 'Export cairn.trace.v1 logs', category: 'Datasets', cli: 'python scripts/eval_ui.py --out runs/traces.jsonl' },
  { id: 'c6', title: 'Audit license compliance', category: 'Datasets', cli: 'python scripts/check_licenses.py --apache-only' },
  { id: 'c7', title: 'Verify single UI candidate', category: 'Verifiers', cli: 'node harness/verify_ui.mjs --input spec.json' },
  { id: 'c8', title: 'Run batch UI verifier suite', category: 'Verifiers', cli: 'node harness/verify_ui.mjs --batch all12.json' },
];

const CATEGORIES: Category[] = ['All', 'Models', 'Datasets', 'Verifiers'];

export default function App() {
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState<Category>('All');
  const [selected, setSelected] = useState<CommandEntry>(COMMANDS[0]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return COMMANDS.filter((cmd) => {
      if (category !== 'All' && cmd.category !== category) return false;
      if (!q) return true;
      return cmd.title.toLowerCase().includes(q) || cmd.cli.toLowerCase().includes(q);
    });
  }, [query, category]);

  return (
    <main>
      <h1>Cairn Command Index</h1>
      <p className="lead">
        Filter CLI workflows across model packaging, datasets, and browser verifiers.
      </p>

      <search className="search-box">
        <div className="search-row">
          <div className="search-field">
            <label htmlFor="cmd-search">Search commands</label>
            <input
              id="cmd-search"
              type="search"
              autoCorrect="off"
              autoCapitalize="none"
              spellCheck={false}
              data-testid="cmd-search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
          <button
            type="button"
            data-testid="clear-search"
            onClick={() => setQuery('')}
          >
            Clear search
          </button>
        </div>

        <div className="cat-row" role="group" aria-label="Filter by category">
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              type="button"
              data-testid={`cat-${cat.toLowerCase()}`}
              aria-pressed={category === cat}
              className={category === cat ? 'primary' : ''}
              onClick={() => setCategory(cat)}
            >
              {cat}
            </button>
          ))}
        </div>
      </search>

      <p role="status" className="count-line" data-testid="cmd-count">
        Showing {filtered.length} of {COMMANDS.length} commands.
      </p>

      <div className="cmd-layout">
        <ul className="cmd-list">
          {filtered.map((cmd) => (
            <li key={cmd.id}>
              <button
                type="button"
                className={`cmd-item ${selected.id === cmd.id ? 'is-selected' : ''}`}
                data-testid="cmd-item"
                onClick={() => setSelected(cmd)}
              >
                <span className="cmd-title">{cmd.title}</span>
                <span className="cmd-cat">{cmd.category}</span>
              </button>
            </li>
          ))}
        </ul>

        <section className="preview-pane" aria-labelledby="preview-heading">
          <h2 id="preview-heading">Selected Command</h2>
          <p className="preview-title">{selected.title}</p>
          <pre className="preview-code" data-testid="cmd-preview">
            <code>{selected.cli}</code>
          </pre>
        </section>
      </div>
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.search-box {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 1rem;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
  margin-block-end: 0.75rem;
}

.search-row {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 0.75rem;
}

.search-field {
  flex: 1 1 14rem;
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
}

.search-field label {
  font-weight: 600;
}

.search-field input {
  font-size: max(1rem, 1em);
  min-block-size: 2.75rem;
  padding: 0.5rem 0.75rem;
  border: 1px solid var(--border);
  border-radius: 0.375rem;
  background-color: var(--bg-surface);
  inline-size: 100%;
}

.cat-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.count-line {
  margin: 0 0 0.75rem;
  color: var(--text-muted);
}

.cmd-layout {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr));
  gap: 1rem;
  align-items: start;
}

.cmd-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.5rem;
}

.cmd-item {
  inline-size: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  text-align: start;
}

.cmd-item.is-selected {
  border-color: var(--accent);
  border-width: 2px;
}

.cmd-cat {
  font-size: 0.875rem;
  color: var(--text-muted);
}

.preview-pane {
  padding: 1.25rem;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
}

.preview-pane h2 {
  margin: 0 0 0.5rem;
  font-size: 1.125rem;
}

.preview-title {
  margin: 0 0 0.75rem;
  font-weight: 600;
}

.preview-code {
  margin: 0;
  padding: 0.75rem;
  background-color: var(--bg-subtle);
  border: 1px solid var(--border);
  border-radius: 0.375rem;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-word;
}
""",
    },
    # ------------------------------------------------------------------
    # 11. Filterable Structured Log Inspector (telemetry)
    # ------------------------------------------------------------------
    {
        "task_id": "filterable_log_inspector",
        "title": "Filterable Structured Log Inspector",
        "category": "telemetry",
        "prompt": (
            "Build a Filterable Structured Log Inspector in React + TypeScript.\n"
            "Requirements:\n"
            "- Semantic `<main>` with a single `<h1>` ('Verifier Execution Logs').\n"
            "- `<search>` toolbar with `<label htmlFor='log-query'>` + `<input id='log-query' type='search' data-testid='log-query'>`, severity filter buttons (`ALL`, `INFO`, `WARN`, `ERROR` with `data-testid='sev-<lowercase>'` and `aria-pressed`), and a 'Reset filters' button (`data-testid='reset-logs'`).\n"
            "- Display 6 structured log entries (2 `INFO`, 2 `WARN`, 2 `ERROR`, where one `ERROR` mentions `CUDA OOM`) rendered inside `[data-testid='log-entry']`.\n"
            "- Each entry includes an expandable 'Inspect payload' `<button type='button' aria-expanded>` (`data-testid='toggle-payload'`) that reveals structured JSON details (`data-testid='log-payload'`).\n"
            "- Zero horizontal overflow on 390px mobile."
        ),
        "behavior_checks": [
            {"action": "assertCount", "selector": "[data-testid='log-entry']", "count": 6},
            {"action": "click", "selector": "[data-testid='sev-error']"},
            {"action": "assertCount", "selector": "[data-testid='log-entry']", "count": 2},
            {"action": "fill", "selector": "[data-testid='log-query']", "value": "OOM"},
            {"action": "assertCount", "selector": "[data-testid='log-entry']", "count": 1},
            {"action": "click", "selector": "[data-testid='toggle-payload']"},
            {"action": "assertVisible", "selector": "[data-testid='log-payload']"},
            {"action": "click", "selector": "[data-testid='reset-logs']"},
            {"action": "assertCount", "selector": "[data-testid='log-entry']", "count": 6},
        ],
        "reference_tsx": """\
import { useMemo, useState } from 'react';

type Severity = 'ALL' | 'INFO' | 'WARN' | 'ERROR';

interface LogEntry {
  id: string;
  ts: string;
  level: Exclude<Severity, 'ALL'>;
  service: string;
  message: string;
  payload: Record<string, string | number>;
}

const LOG_ENTRIES: LogEntry[] = [
  { id: 'l1', ts: '09:12:01.104', level: 'INFO', service: 'tsc-worker', message: 'Strict TypeScript check passed', payload: { errors: 0, elapsed_ms: 214 } },
  { id: 'l2', ts: '09:12:01.482', level: 'INFO', service: 'vite-bundler', message: 'Production bundle written to dist/', payload: { chunks: 2, elapsed_ms: 378 } },
  { id: 'l3', ts: '09:12:02.011', level: 'WARN', service: 'wcag-audit', message: 'Muted badge near 4.6:1 contrast margin', payload: { ratio: 4.62, threshold: 4.5 } },
  { id: 'l4', ts: '09:12:02.390', level: 'WARN', service: 'mobile-audit', message: 'Table container triggered stacked card layout', payload: { viewport_px: 390 } },
  { id: 'l5', ts: '09:12:03.005', level: 'ERROR', service: 'llama-server', message: 'CUDA OOM on batch size 4 context 16384', payload: { requested_mib: 4412, free_mib: 3890 } },
  { id: 'l6', ts: '09:12:03.620', level: 'ERROR', service: 'browser-runner', message: 'Uncaught ReferenceError during render mount', payload: { task_id: 'modal_draft_v0' } },
];

const SEVERITIES: Severity[] = ['ALL', 'INFO', 'WARN', 'ERROR'];

export default function App() {
  const [query, setQuery] = useState('');
  const [severity, setSeverity] = useState<Severity>('ALL');
  const [expandedId, setExpandedId] = useState<string | null>(null);

  const visibleLogs = useMemo(() => {
    const q = query.trim().toLowerCase();
    return LOG_ENTRIES.filter((entry) => {
      if (severity !== 'ALL' && entry.level !== severity) return false;
      if (!q) return true;
      return (
        entry.message.toLowerCase().includes(q) ||
        entry.service.toLowerCase().includes(q)
      );
    });
  }, [query, severity]);

  function resetFilters() {
    setQuery('');
    setSeverity('ALL');
    setExpandedId(null);
  }

  return (
    <main>
      <h1>Verifier Execution Logs</h1>
      <p className="lead">
        Inspect structured compiler, bundler, and headless Chrome events by severity.
      </p>

      <search className="log-toolbar">
        <div className="query-block">
          <label htmlFor="log-query">Filter logs</label>
          <input
            id="log-query"
            type="search"
            autoCorrect="off"
            autoCapitalize="none"
            spellCheck={false}
            data-testid="log-query"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>

        <div className="sev-group" role="group" aria-label="Filter by severity">
          {SEVERITIES.map((sev) => (
            <button
              key={sev}
              type="button"
              data-testid={`sev-${sev.toLowerCase()}`}
              aria-pressed={severity === sev}
              className={severity === sev ? 'primary' : ''}
              onClick={() => setSeverity(sev)}
            >
              {sev}
            </button>
          ))}
        </div>

        <button type="button" data-testid="reset-logs" onClick={resetFilters}>
          Reset filters
        </button>
      </search>

      <p role="status" className="log-count">
        Showing {visibleLogs.length} of {LOG_ENTRIES.length} log entries.
      </p>

      <ul className="log-list">
        {visibleLogs.map((entry) => {
          const isOpen = expandedId === entry.id;
          return (
            <li key={entry.id} className="log-entry" data-testid="log-entry">
              <div className="log-row">
                <span className="log-ts num">{entry.ts}</span>
                <span className={`sev-badge sev-${entry.level.toLowerCase()}`}>
                  {entry.level}
                </span>
                <span className="log-service">{entry.service}</span>
                <span className="log-msg">{entry.message}</span>
                <button
                  type="button"
                  data-testid="toggle-payload"
                  aria-expanded={isOpen}
                  onClick={() => setExpandedId(isOpen ? null : entry.id)}
                >
                  {isOpen ? 'Hide payload' : 'Inspect payload'}
                </button>
              </div>
              {isOpen && (
                <pre className="log-payload" data-testid="log-payload">
                  <code>{JSON.stringify(entry.payload, null, 2)}</code>
                </pre>
              )}
            </li>
          );
        })}
      </ul>
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.log-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 0.75rem;
  padding: 1rem;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
  margin-block-end: 0.75rem;
}

.query-block {
  flex: 1 1 12rem;
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
}

.query-block label {
  font-weight: 600;
}

.query-block input {
  font-size: max(1rem, 1em);
  min-block-size: 2.75rem;
  padding: 0.5rem 0.75rem;
  border: 1px solid var(--border);
  border-radius: 0.375rem;
  background-color: var(--bg-surface);
  inline-size: 100%;
}

.sev-group {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
}

.log-count {
  margin: 0 0 0.75rem;
  color: var(--text-muted);
}

.log-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.65rem;
}

.log-entry {
  padding: 0.85rem 1rem;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
}

.log-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.6rem;
}

.log-ts {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.875rem;
  color: var(--text-muted);
}

.sev-badge {
  padding: 0.15rem 0.45rem;
  border-radius: 0.25rem;
  font-size: 0.8125rem;
  font-weight: 700;
  border: 1px solid var(--border);
}

.sev-info {
  background-color: var(--bg-subtle);
  color: var(--text-primary);
}

.sev-warn {
  background-color: var(--warn-bg);
  color: var(--warn);
  border-color: var(--warn);
}

.sev-error {
  background-color: var(--danger-bg);
  color: var(--danger);
  border-color: var(--danger);
}

.log-service {
  font-weight: 600;
}

.log-msg {
  flex: 1 1 12rem;
}

.log-payload {
  margin: 0.75rem 0 0;
  padding: 0.75rem;
  background-color: var(--bg-subtle);
  border: 1px solid var(--border);
  border-radius: 0.375rem;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-word;
}
""",
    },
    # ------------------------------------------------------------------
    # 12. Accessible Alert / Toast Notification Queue (telemetry)
    # ------------------------------------------------------------------
    {
        "task_id": "toast_notification_queue",
        "title": "Accessible Alert & Toast Notification Queue",
        "category": "telemetry",
        "prompt": (
            "Build a Persistent Accessible Notification Queue with ARIA live announcements and Notification History in React + TypeScript.\n"
            "Requirements:\n"
            "- Semantic `<main>` with a single `<h1>` ('Verification Notification Center').\n"
            "- Provide trigger buttons: 'Emit build notice' (`data-testid='emit-info'`), 'Emit contrast warning' (`data-testid='emit-warn'`), and 'Dismiss all' (`data-testid='dismiss-all'`).\n"
            "- Pre-mount an `aria-live='polite'` announcer (`data-testid='live-announcer'`) that announces only the visible message text (never control labels) when a new toast is added.\n"
            "- Render active persistent notifications inside `<section role='region' aria-label='Notifications'>` with `[data-testid='toast-item']`, each having an explicit accessible Dismiss `<button type='button' data-testid='dismiss-toast'>`.\n"
            "- Record every emitted notification in a persistent Notification History counter/list (`data-testid='history-count'`) so dismissed alerts remain reviewable."
        ),
        "behavior_checks": [
            {"action": "assertCount", "selector": "[data-testid='toast-item']", "count": 0},
            {"action": "click", "selector": "[data-testid='emit-info']"},
            {"action": "assertCount", "selector": "[data-testid='toast-item']", "count": 1},
            {"action": "assertText", "selector": "[data-testid='live-announcer']", "contains": "Vite production build succeeded"},
            {"action": "click", "selector": "[data-testid='emit-warn']"},
            {"action": "assertCount", "selector": "[data-testid='toast-item']", "count": 2},
            {"action": "click", "selector": "[data-testid='dismiss-toast']"},
            {"action": "assertCount", "selector": "[data-testid='toast-item']", "count": 1},
            {"action": "click", "selector": "[data-testid='dismiss-all']"},
            {"action": "assertCount", "selector": "[data-testid='toast-item']", "count": 0},
            {"action": "assertText", "selector": "[data-testid='history-count']", "contains": "2"},
        ],
        "reference_tsx": """\
import { useRef, useState } from 'react';

interface ToastNotice {
  id: number;
  kind: 'info' | 'warning';
  message: string;
  timestamp: string;
}

export default function App() {
  const [active, setActive] = useState<ToastNotice[]>([]);
  const [history, setHistory] = useState<ToastNotice[]>([]);
  const [announcement, setAnnouncement] = useState('');
  const nextId = useRef(1);

  function enqueue(kind: 'info' | 'warning', message: string) {
    const id = nextId.current;
    nextId.current += 1;
    const notice: ToastNotice = {
      id,
      kind,
      message,
      timestamp: `09:15:${String(10 + id).padStart(2, '0')}`,
    };
    setActive((prev) => [...prev, notice]);
    setHistory((prev) => [notice, ...prev]);
    setAnnouncement(message);
  }

  function dismissOne(id: number) {
    setActive((prev) => prev.filter((item) => item.id !== id));
  }

  function dismissAll() {
    setActive([]);
    setAnnouncement('All active notifications dismissed.');
  }

  return (
    <main>
      <h1>Verification Notification Center</h1>
      <p className="lead">
        Persistent status notifications with polite screen-reader announcements and reviewable history.
      </p>

      <div className="trigger-bar">
        <button
          type="button"
          className="primary"
          data-testid="emit-info"
          onClick={() => enqueue('info', 'Vite production build succeeded with zero warnings.')}
        >
          Emit build notice
        </button>
        <button
          type="button"
          data-testid="emit-warn"
          onClick={() => enqueue('warning', 'Contrast audit flagged 1 muted label for review.')}
        >
          Emit contrast warning
        </button>
        <button
          type="button"
          data-testid="dismiss-all"
          onClick={dismissAll}
        >
          Dismiss all
        </button>
      </div>

      <p className="sr-only">Screen reader notification announcements</p>
      <div
        className="sr-only"
        aria-live="polite"
        aria-atomic="true"
        data-testid="live-announcer"
      >
        {announcement}
      </div>

      <section
        role="region"
        aria-label="Notifications"
        className="toast-region"
      >
        <h2>Active Notifications ({active.length})</h2>
        {active.length === 0 ? (
          <p className="empty-note">No active notifications.</p>
        ) : (
          <ul className="toast-stack">
            {active.map((toast) => (
              <li
                key={toast.id}
                className={`toast-item toast-${toast.kind}`}
                data-testid="toast-item"
              >
                <div className="toast-copy">
                  <span className="toast-kind">
                    {toast.kind === 'warning' ? 'Warning' : 'Notice'}
                  </span>
                  <span>{toast.message}</span>
                </div>
                <button
                  type="button"
                  data-testid="dismiss-toast"
                  aria-label={`Dismiss notification: ${toast.message}`}
                  onClick={() => dismissOne(toast.id)}
                >
                  Dismiss
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="history-region" aria-labelledby="history-heading">
        <h2 id="history-heading">
          Notification History (<span data-testid="history-count">{history.length}</span>)
        </h2>
        {history.length === 0 ? (
          <p className="empty-note">No past events recorded yet.</p>
        ) : (
          <ul className="history-list">
            {history.map((item) => (
              <li key={item.id} className="history-row">
                <span className="num">{item.timestamp}</span>
                <span>{item.message}</span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.trigger-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem;
  margin-block-end: 1.25rem;
}

.toast-region,
.history-region {
  padding: 1.25rem;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
  margin-block-end: 1rem;
}

.toast-region h2,
.history-region h2 {
  margin: 0 0 0.75rem;
  font-size: 1.125rem;
}

.empty-note {
  margin: 0;
  color: var(--text-muted);
}

.toast-stack,
.history-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.65rem;
}

.toast-item {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.85rem 1rem;
  border-radius: 0.375rem;
  border: 1px solid var(--border);
}

.toast-info {
  background-color: var(--bg-subtle);
}

.toast-warning {
  background-color: var(--warn-bg);
  border-color: var(--warn);
}

.toast-copy {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  flex: 1 1 14rem;
}

.toast-kind {
  font-weight: 700;
}

.toast-warning .toast-kind {
  color: var(--warn);
}

.history-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  padding: 0.5rem 0;
  border-block-end: 1px solid var(--border);
}

.history-row:last-child {
  border-block-end: 0;
}
""",
    },
]
