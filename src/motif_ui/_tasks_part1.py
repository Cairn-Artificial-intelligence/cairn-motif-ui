"""Tasks 1-6 (tables, dialogs, forms) for the Cairn Motif-UI benchmark suite."""

from __future__ import annotations

BASE_TOKENS_CSS = """\
:root {
  --bg-page-light: #f8fafc;
  --bg-surface-light: #ffffff;
  --bg-subtle-light: #f1f5f9;
  --text-primary-light: #0f172a;
  --text-muted-light: #334155;
  --border-light: #cbd5e1;
  --accent-light: #1d4ed8;
  --accent-text-light: #ffffff;
  --danger-light: #b91c1c;
  --danger-bg-light: #fef2f2;
  --success-light: #166534;
  --success-bg-light: #f0fdf4;
  --warn-light: #92400e;
  --warn-bg-light: #fffbeb;

  --bg-page-dark: #0b1120;
  --bg-surface-dark: #111827;
  --bg-subtle-dark: #1e293b;
  --text-primary-dark: #f8fafc;
  --text-muted-dark: #cbd5e1;
  --border-dark: #334155;
  --accent-dark: #93c5fd;
  --accent-text-dark: #0b1120;
  --danger-dark: #fca5a5;
  --danger-bg-dark: #450a0a;
  --success-dark: #86efac;
  --success-bg-dark: #052e16;
  --warn-dark: #fcd34d;
  --warn-bg-dark: #451a03;

  --bg-page: var(--bg-page-light);
  --bg-surface: var(--bg-surface-light);
  --bg-subtle: var(--bg-subtle-light);
  --text-primary: var(--text-primary-light);
  --text-muted: var(--text-muted-light);
  --border: var(--border-light);
  --accent: var(--accent-light);
  --accent-text: var(--accent-text-light);
  --danger: var(--danger-light);
  --danger-bg: var(--danger-bg-light);
  --success: var(--success-light);
  --success-bg: var(--success-bg-light);
  --warn: var(--warn-light);
  --warn-bg: var(--warn-bg-light);

  color-scheme: light dark;
}

@media (prefers-color-scheme: dark) {
  :root {
    --bg-page: var(--bg-page-dark);
    --bg-surface: var(--bg-surface-dark);
    --bg-subtle: var(--bg-subtle-dark);
    --text-primary: var(--text-primary-dark);
    --text-muted: var(--text-muted-dark);
    --border: var(--border-dark);
    --accent: var(--accent-dark);
    --accent-text: var(--accent-text-dark);
    --danger: var(--danger-dark);
    --danger-bg: var(--danger-bg-dark);
    --success: var(--success-dark);
    --success-bg: var(--success-bg-dark);
    --warn: var(--warn-dark);
    --warn-bg: var(--warn-bg-dark);
  }
}

@supports (color: light-dark(white, black)) {
  :root {
    --bg-page: light-dark(var(--bg-page-light), var(--bg-page-dark));
    --bg-surface: light-dark(var(--bg-surface-light), var(--bg-surface-dark));
    --bg-subtle: light-dark(var(--bg-subtle-light), var(--bg-subtle-dark));
    --text-primary: light-dark(var(--text-primary-light), var(--text-primary-dark));
    --text-muted: light-dark(var(--text-muted-light), var(--text-muted-dark));
    --border: light-dark(var(--border-light), var(--border-dark));
    --accent: light-dark(var(--accent-light), var(--accent-dark));
    --accent-text: light-dark(var(--accent-text-light), var(--accent-text-dark));
    --danger: light-dark(var(--danger-light), var(--danger-dark));
    --danger-bg: light-dark(var(--danger-bg-light), var(--danger-bg-dark));
    --success: light-dark(var(--success-light), var(--success-dark));
    --success-bg: light-dark(var(--success-bg-light), var(--success-bg-dark));
    --warn: light-dark(var(--warn-light), var(--warn-dark));
    --warn-bg: light-dark(var(--warn-bg-light), var(--warn-bg-dark));
  }
}

*, *::before, *::after {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
  line-height: 1.5;
  background-color: var(--bg-page);
  color: var(--text-primary);
}

main {
  max-inline-size: 64rem;
  margin-inline: auto;
  padding: 1.5rem 1rem;
}

h1 {
  margin: 0 0 0.5rem;
  font-size: clamp(1.375rem, 2.5vw, 1.875rem);
  line-height: 1.2;
}

.lead {
  margin: 0 0 1.25rem;
  color: var(--text-muted);
}

button, input, select, textarea {
  font: inherit;
  color: inherit;
}

button {
  min-inline-size: 2.5rem;
  min-block-size: 2.5rem;
  padding: 0.5rem 0.9rem;
  border-radius: 0.375rem;
  border: 1px solid var(--border);
  background-color: var(--bg-surface);
  color: var(--text-primary);
  cursor: pointer;
}

button.primary {
  background-color: var(--accent);
  border-color: var(--accent);
  color: var(--accent-text);
  font-weight: 600;
}

button.danger {
  background-color: var(--danger);
  border-color: var(--danger);
  color: #ffffff;
  font-weight: 600;
}

:focus-visible {
  outline: 3px solid var(--accent);
  outline-offset: 2px;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
  border: 0;
}

.num {
  font-variant-numeric: tabular-nums;
}
"""


TASKS_PART_1: list[dict] = [
    # ------------------------------------------------------------------
    # 1. Sortable Responsive Benchmark Table (tables)
    # ------------------------------------------------------------------
    {
        "task_id": "sortable_benchmark_table",
        "title": "Sortable Responsive Benchmark Table",
        "category": "tables",
        "prompt": (
            "Build a Sortable Responsive Benchmark Table for compact local models in React + TypeScript.\n"
            "Requirements:\n"
            "- Render inside a semantic `<main>` with a single `<h1>` heading ('Model Evaluation Leaderboard').\n"
            "- Include a scrollable region `<div role='region' aria-labelledby='bench-caption' tabIndex={0} className='table-wrapper'>` "
            "with CSS `container-type: inline-size` and `@container (width < 600px)` stacked mobile rows so there is zero horizontal overflow at 390px.\n"
            "- Semantic `<table>` with `<caption id='bench-caption'>`, `<thead>`, `<tbody>`, and `<th scope='col'>` headers containing native `<button type='button'>` sort controls.\n"
            "- Columns: Model (text, `data-testid='sort-model'`), Pass@1 (number %, `data-testid='sort-pass'`), VRAM (number GiB, `data-testid='sort-vram'`), Speed (number tok/s, `data-testid='sort-speed'`).\n"
            "- Rows (initial data): `Gemma-4-E2B` (71.2%, 1.92 GiB, 84.5 tok/s), `Qwen3.5-4B` (78.4%, 2.86 GiB, 52.1 tok/s), `Motif-UI-4B` (86.7%, 2.41 GiB, 64.3 tok/s), `Gemma-4-E4B` (81.5%, 3.12 GiB, 46.8 tok/s).\n"
            "- Clicking a column header button sorts ascending on first click and toggles descending on repeat click; set `aria-sort='ascending'|'descending'` ONLY on the active `<th>` (omit on unsorted headers).\n"
            "- Announce sort changes in a `<div role='status' data-testid='sort-status'>` and mark each body row with `data-testid='bench-row'`."
        ),
        "behavior_checks": [
            {"action": "assertCount", "selector": "[data-testid='bench-row']", "count": 4},
            {"action": "click", "selector": "[data-testid='sort-pass']"},
            {"action": "assertAttr", "selector": "th:has([data-testid='sort-pass'])", "attr": "aria-sort", "value": "ascending"},
            {"action": "assertText", "selector": "[data-testid='bench-row']", "contains": "Gemma-4-E2B"},
            {"action": "click", "selector": "[data-testid='sort-pass']"},
            {"action": "assertAttr", "selector": "th:has([data-testid='sort-pass'])", "attr": "aria-sort", "value": "descending"},
            {"action": "assertText", "selector": "[data-testid='bench-row']", "contains": "Motif-UI-4B"},
            {"action": "assertText", "selector": "[data-testid='sort-status']", "contains": "descending"},
            {"action": "click", "selector": "[data-testid='sort-model']"},
            {"action": "assertAttr", "selector": "th:has([data-testid='sort-pass'])", "attr": "aria-sort", "absent": True},
            {"action": "assertAttr", "selector": "th:has([data-testid='sort-model'])", "attr": "aria-sort", "value": "ascending"},
            {"action": "assertText", "selector": "[data-testid='bench-row']", "contains": "Gemma-4-E2B"},
        ],
        "reference_tsx": """\
import { useMemo, useState } from 'react';

interface BenchRow {
  id: string;
  model: string;
  passRate: number;
  vramGib: number;
  tokPerSec: number;
}

type SortKey = 'model' | 'passRate' | 'vramGib' | 'tokPerSec';
type SortDir = 'ascending' | 'descending';

const INITIAL_ROWS: BenchRow[] = [
  { id: 'gemma-e2b', model: 'Gemma-4-E2B', passRate: 71.2, vramGib: 1.92, tokPerSec: 84.5 },
  { id: 'qwen35-4b', model: 'Qwen3.5-4B', passRate: 78.4, vramGib: 2.86, tokPerSec: 52.1 },
  { id: 'motif-ui-4b', model: 'Motif-UI-4B', passRate: 86.7, vramGib: 2.41, tokPerSec: 64.3 },
  { id: 'gemma-e4b', model: 'Gemma-4-E4B', passRate: 81.5, vramGib: 3.12, tokPerSec: 46.8 },
];

const COLLATOR = new Intl.Collator(undefined, { numeric: true, sensitivity: 'base' });

const COLUMN_META: Array<{ key: SortKey; label: string; testId: string }> = [
  { key: 'model', label: 'Model', testId: 'sort-model' },
  { key: 'passRate', label: 'Pass@1', testId: 'sort-pass' },
  { key: 'vramGib', label: 'VRAM', testId: 'sort-vram' },
  { key: 'tokPerSec', label: 'Speed', testId: 'sort-speed' },
];

export default function App() {
  const [sortKey, setSortKey] = useState<SortKey | null>(null);
  const [sortDir, setSortDir] = useState<SortDir>('ascending');

  const sortedRows = useMemo(() => {
    if (!sortKey) return INITIAL_ROWS;
    const factor = sortDir === 'ascending' ? 1 : -1;
    return [...INITIAL_ROWS].sort((a, b) => {
      if (sortKey === 'model') {
        return factor * COLLATOR.compare(a.model, b.model);
      }
      return factor * (a[sortKey] - b[sortKey]);
    });
  }, [sortKey, sortDir]);

  function handleSort(key: SortKey) {
    if (sortKey === key) {
      setSortDir((prev) => (prev === 'ascending' ? 'descending' : 'ascending'));
    } else {
      setSortKey(key);
      setSortDir('ascending');
    }
  }

  const activeLabel = COLUMN_META.find((c) => c.key === sortKey)?.label;
  const statusText = activeLabel
    ? `Sorted by ${activeLabel}, ${sortDir}, ${sortedRows.length} models.`
    : `Showing ${sortedRows.length} models in default order.`;

  return (
    <main>
      <h1>Model Evaluation Leaderboard</h1>
      <p className="lead">
        Deterministic TypeScript, Vite, and headless Chrome results on 4 GB consumer GPUs.
      </p>

      <div
        role="region"
        aria-labelledby="bench-caption"
        tabIndex={0}
        className="table-wrapper"
      >
        <table className="bench-table">
          <caption id="bench-caption">Compact 2B-4B UI benchmark summary</caption>
          <thead>
            <tr>
              {COLUMN_META.map((col) => {
                const isActive = sortKey === col.key;
                return (
                  <th
                    key={col.key}
                    scope="col"
                    aria-sort={isActive ? sortDir : undefined}
                  >
                    <button
                      type="button"
                      className="sort-btn"
                      data-testid={col.testId}
                      aria-description="Sortable"
                      onClick={() => handleSort(col.key)}
                    >
                      <span>{col.label}</span>
                      <span className="sort-indicator" aria-hidden="true">
                        {isActive ? (sortDir === 'ascending' ? '▲' : '▼') : '↕'}
                      </span>
                    </button>
                  </th>
                );
              })}
            </tr>
          </thead>
          <tbody>
            {sortedRows.map((row) => (
              <tr key={row.id} data-testid="bench-row">
                <th scope="row">{row.model}</th>
                <td className="num" data-value={row.passRate}>
                  {row.passRate.toFixed(1)}%
                </td>
                <td className="num" data-value={row.vramGib}>
                  {row.vramGib.toFixed(2)} GiB
                </td>
                <td className="num" data-value={row.tokPerSec}>
                  {row.tokPerSec.toFixed(1)} tok/s
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div role="status" className="status-line" data-testid="sort-status">
        {statusText}
      </div>
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.table-wrapper {
  overflow-x: auto;
  max-inline-size: 100%;
  container-type: inline-size;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
}

.bench-table {
  inline-size: 100%;
  border-collapse: separate;
  border-spacing: 0;
  --label-2: "Pass@1";
  --label-3: "VRAM";
  --label-4: "Speed";
}

.bench-table caption {
  text-align: start;
  padding: 0.75rem 1rem;
  font-weight: 600;
  border-block-end: 1px solid var(--border);
  background-color: var(--bg-subtle);
}

.bench-table thead th {
  position: sticky;
  inset-block-start: 0;
  z-index: 1;
  padding: 0;
  text-align: start;
  background-color: var(--bg-subtle);
  border-block-end: 2px solid var(--border);
}

.sort-btn {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  inline-size: 100%;
  min-block-size: 2.75rem;
  padding: 0.65rem 1rem;
  border: 0;
  border-radius: 0;
  background-color: transparent;
  font-weight: 600;
  text-align: start;
}

.sort-btn:hover {
  background-color: var(--bg-surface);
}

.sort-indicator {
  font-size: 0.85em;
  color: var(--text-muted);
}

.bench-table tbody th,
.bench-table tbody td {
  padding: 0.75rem 1rem;
  border-block-end: 1px solid var(--border);
  text-align: start;
  background-color: var(--bg-surface);
}

.bench-table tbody tr:last-child th,
.bench-table tbody tr:last-child td {
  border-block-end: 0;
}

.status-line {
  margin-block-start: 0.875rem;
  font-size: 0.9375rem;
  color: var(--text-muted);
}

@container (width < 600px) {
  .bench-table,
  .bench-table thead,
  .bench-table tbody,
  .bench-table tr,
  .bench-table th,
  .bench-table td {
    display: block;
  }

  .bench-table thead {
    display: none;
  }

  .bench-table tbody tr {
    margin: 0.75rem;
    border: 1px solid var(--border);
    border-radius: 0.375rem;
    overflow: hidden;
  }

  .bench-table tbody th {
    background-color: var(--bg-subtle);
    font-weight: 700;
  }

  .bench-table tbody td {
    display: flex;
    justify-content: space-between;
    gap: 0.75rem;
  }

  .bench-table tbody td:nth-child(2)::before {
    content: var(--label-2);
    color: var(--text-muted);
    font-weight: 600;
  }

  .bench-table tbody td:nth-child(3)::before {
    content: var(--label-3);
    color: var(--text-muted);
    font-weight: 600;
  }

  .bench-table tbody td:nth-child(4)::before {
    content: var(--label-4);
    color: var(--text-muted);
    font-weight: 600;
  }
}
""",
    },
    # ------------------------------------------------------------------
    # 2. Model Checkpoint Diff Comparison View (tables)
    # ------------------------------------------------------------------
    {
        "task_id": "diff_comparison_view",
        "title": "Model Checkpoint Diff Comparison View",
        "category": "tables",
        "prompt": (
            "Build a Checkpoint Diff Comparison View comparing Base vs RLVR configuration and metric rows in React + TypeScript.\n"
            "Requirements:\n"
            "- Semantic `<main>` with a single `<h1>` ('Checkpoint Diff Inspector').\n"
            "- Include a `<label>`-associated checkbox (`id='changed-only'`, `data-testid='changed-only'`) labeled 'Show changed rows only'.\n"
            "- Include two view mode toggle buttons (`data-testid='mode-split'` 'Split view' and `data-testid='mode-unified'` 'Unified view') using `aria-pressed`.\n"
            "- Display 5 comparison items (3 changed, 2 unchanged) inside a responsive container so mobile 390px has zero horizontal overflow.\n"
            "- Mark each rendered diff row with `data-testid='diff-row'` and include non-color change markers (`+`, `-`, `~`, `=`).\n"
            "- Announce visible row count and view mode in `<p role='status' data-testid='diff-summary'>`."
        ),
        "behavior_checks": [
            {"action": "assertCount", "selector": "[data-testid='diff-row']", "count": 5},
            {"action": "assertAttr", "selector": "[data-testid='mode-split']", "attr": "aria-pressed", "value": "true"},
            {"action": "check", "selector": "[data-testid='changed-only']"},
            {"action": "assertCount", "selector": "[data-testid='diff-row']", "count": 3},
            {"action": "assertText", "selector": "[data-testid='diff-summary']", "contains": "3 of 5"},
            {"action": "click", "selector": "[data-testid='mode-unified']"},
            {"action": "assertAttr", "selector": "[data-testid='mode-unified']", "attr": "aria-pressed", "value": "true"},
            {"action": "assertText", "selector": "[data-testid='diff-summary']", "contains": "Unified"},
            {"action": "uncheck", "selector": "[data-testid='changed-only']"},
            {"action": "assertCount", "selector": "[data-testid='diff-row']", "count": 5},
        ],
        "reference_tsx": """\
import { useState } from 'react';

interface DiffItem {
  key: string;
  baseValue: string;
  candidateValue: string;
  status: 'changed' | 'unchanged';
}

const DIFF_ITEMS: DiffItem[] = [
  { key: 'quantization', baseValue: 'FP16 (7.6 GiB)', candidateValue: 'Q6_K (2.41 GiB)', status: 'changed' },
  { key: 'context_length', baseValue: '8192 tokens', candidateValue: '8192 tokens', status: 'unchanged' },
  { key: 'pass_at_1', baseValue: '58.3%', candidateValue: '83.3%', status: 'changed' },
  { key: 'wcag_aa_clean', baseValue: '66.7%', candidateValue: '100.0%', status: 'changed' },
  { key: 'chat_template', baseValue: 'chatml-v2', candidateValue: 'chatml-v2', status: 'unchanged' },
];

export default function App() {
  const [changedOnly, setChangedOnly] = useState(false);
  const [viewMode, setViewMode] = useState<'split' | 'unified'>('split');

  const visibleItems = changedOnly
    ? DIFF_ITEMS.filter((item) => item.status === 'changed')
    : DIFF_ITEMS;

  return (
    <main>
      <h1>Checkpoint Diff Inspector</h1>
      <p className="lead">
        Compare baseline weights against Stage-B RLVR candidate configuration and metrics.
      </p>

      <div className="toolbar">
        <div className="mode-group" role="group" aria-label="Diff layout">
          <button
            type="button"
            data-testid="mode-split"
            aria-pressed={viewMode === 'split'}
            className={viewMode === 'split' ? 'primary' : ''}
            onClick={() => setViewMode('split')}
          >
            Split view
          </button>
          <button
            type="button"
            data-testid="mode-unified"
            aria-pressed={viewMode === 'unified'}
            className={viewMode === 'unified' ? 'primary' : ''}
            onClick={() => setViewMode('unified')}
          >
            Unified view
          </button>
        </div>

        <label htmlFor="changed-only" className="checkbox-label">
          <input
            id="changed-only"
            type="checkbox"
            data-testid="changed-only"
            checked={changedOnly}
            onChange={(e) => setChangedOnly(e.target.checked)}
          />
          <span>Show changed rows only</span>
        </label>
      </div>

      <p role="status" className="summary" data-testid="diff-summary">
        {viewMode === 'split' ? 'Split' : 'Unified'} view — showing {visibleItems.length} of {DIFF_ITEMS.length} entries.
      </p>

      <div className="diff-shell" role="region" aria-label="Checkpoint comparison">
        {viewMode === 'split' ? (
          <table className="diff-table">
            <thead>
              <tr>
                <th scope="col">Field</th>
                <th scope="col">Base</th>
                <th scope="col">RLVR Candidate</th>
                <th scope="col">Delta</th>
              </tr>
            </thead>
            <tbody>
              {visibleItems.map((item) => (
                <tr key={item.key} data-testid="diff-row" className={`row-${item.status}`}>
                  <th scope="row">
                    <code>{item.key}</code>
                  </th>
                  <td className="num">{item.baseValue}</td>
                  <td className="num">{item.candidateValue}</td>
                  <td>
                    <span className={`badge badge-${item.status}`}>
                      {item.status === 'changed' ? '~ Changed' : '= Same'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <ul className="unified-list">
            {visibleItems.map((item) => (
              <li key={item.key} data-testid="diff-row" className={`unified-item row-${item.status}`}>
                <div className="unified-key">
                  <code>{item.key}</code>
                  <span className={`badge badge-${item.status}`}>
                    {item.status === 'changed' ? '~ Changed' : '= Same'}
                  </span>
                </div>
                {item.status === 'changed' ? (
                  <div className="unified-lines">
                    <div className="line-del num">- {item.baseValue}</div>
                    <div className="line-add num">+ {item.candidateValue}</div>
                  </div>
                ) : (
                  <div className="line-same num">= {item.baseValue}</div>
                )}
              </li>
            ))}
          </ul>
        )}
      </div>
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  margin-block-end: 1rem;
}

.mode-group {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.checkbox-label {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  min-block-size: 2.5rem;
  padding-inline: 0.25rem;
  cursor: pointer;
}

.checkbox-label input {
  inline-size: 1.25rem;
  block-size: 1.25rem;
  accent-color: var(--accent);
}

.summary {
  margin: 0 0 0.75rem;
  color: var(--text-muted);
}

.diff-shell {
  overflow-x: auto;
  max-inline-size: 100%;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
}

.diff-table {
  inline-size: 100%;
  border-collapse: collapse;
}

.diff-table th,
.diff-table td {
  padding: 0.75rem;
  border-block-end: 1px solid var(--border);
  text-align: start;
}

.diff-table thead th {
  background-color: var(--bg-subtle);
}

.row-changed {
  background-color: var(--warn-bg);
}

.badge {
  display: inline-block;
  padding: 0.15rem 0.5rem;
  border-radius: 0.25rem;
  font-size: 0.875rem;
  font-weight: 600;
  border: 1px solid var(--border);
}

.badge-changed {
  background-color: var(--warn-bg);
  color: var(--warn);
  border-color: var(--warn);
}

.badge-unchanged {
  background-color: var(--bg-subtle);
  color: var(--text-muted);
}

.unified-list {
  list-style: none;
  margin: 0;
  padding: 0;
}

.unified-item {
  padding: 0.85rem 1rem;
  border-block-end: 1px solid var(--border);
}

.unified-item:last-child {
  border-block-end: 0;
}

.unified-key {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  margin-block-end: 0.35rem;
}

.line-del {
  background-color: var(--danger-bg);
  color: var(--danger);
  padding: 0.2rem 0.5rem;
  border-radius: 0.25rem;
  margin-block-end: 0.25rem;
}

.line-add {
  background-color: var(--success-bg);
  color: var(--success);
  padding: 0.2rem 0.5rem;
  border-radius: 0.25rem;
}

.line-same {
  color: var(--text-muted);
  padding: 0.2rem 0.5rem;
}
""",
    },
    # ------------------------------------------------------------------
    # 3. Native <dialog> Confirmation Modal (dialogs)
    # ------------------------------------------------------------------
    {
        "task_id": "native_confirm_dialog",
        "title": "Native <dialog> Confirmation Modal",
        "category": "dialogs",
        "prompt": (
            "Build a Checkpoint Registry list with a native HTML `<dialog>` destructive confirmation modal in React + TypeScript.\n"
            "Requirements:\n"
            "- Semantic `<main>` with a single `<h1>` ('Checkpoint Registry').\n"
            "- Render 3 saved checkpoints (`motif-ui-step-0100`, `motif-ui-step-0200`, `motif-ui-step-0300`), each in `[data-testid='checkpoint-item']` with a Delete button (`data-testid='delete-<id>'`).\n"
            "- Clicking Delete opens a native `<dialog data-testid='confirm-dialog' aria-labelledby='confirm-title'>` using `showModal()`. Do NOT add redundant `role='dialog'` or `aria-modal` attributes to `<dialog>`.\n"
            "- Inside `<dialog>`, include a `<form method='dialog'>` with Cancel (`value='cancel'`, `data-testid='dialog-cancel'`) and Confirm delete (`value='delete'`, `data-testid='dialog-confirm'`).\n"
            "- Handle the native `close` event: read `dialog.returnValue`, delete the selected item ONLY when `returnValue === 'delete'`, and reset `dialog.returnValue = ''` so `Escape` dismissal preserves the item.\n"
            "- Report the latest outcome in `<p role='status' data-testid='registry-status'>`."
        ),
        "behavior_checks": [
            {"action": "assertCount", "selector": "[data-testid='checkpoint-item']", "count": 3},
            {"action": "click", "selector": "[data-testid='delete-motif-ui-step-0100']"},
            {"action": "assertVisible", "selector": "dialog[open][data-testid='confirm-dialog']"},
            {"action": "evalAssert", "expression": "document.querySelector('dialog').open === true", "description": "dialog.open is true"},
            {"action": "press", "key": "Escape"},
            {"action": "assertHidden", "selector": "[data-testid='confirm-dialog']"},
            {"action": "assertCount", "selector": "[data-testid='checkpoint-item']", "count": 3},
            {"action": "assertText", "selector": "[data-testid='registry-status']", "contains": "kept"},
            {"action": "click", "selector": "[data-testid='delete-motif-ui-step-0100']"},
            {"action": "assertVisible", "selector": "dialog[open][data-testid='confirm-dialog']"},
            {"action": "click", "selector": "[data-testid='dialog-confirm']"},
            {"action": "assertHidden", "selector": "[data-testid='confirm-dialog']"},
            {"action": "assertCount", "selector": "[data-testid='checkpoint-item']", "count": 2},
            {"action": "assertText", "selector": "[data-testid='registry-status']", "contains": "Deleted motif-ui-step-0100"},
        ],
        "reference_tsx": """\
import { useRef, useState } from 'react';

interface Checkpoint {
  id: string;
  size: string;
  passRate: string;
}

const INITIAL_CHECKPOINTS: Checkpoint[] = [
  { id: 'motif-ui-step-0100', size: '1.80 GiB', passRate: '75.0%' },
  { id: 'motif-ui-step-0200', size: '2.41 GiB', passRate: '83.3%' },
  { id: 'motif-ui-step-0300', size: '2.41 GiB', passRate: '91.7%' },
];

export default function App() {
  const [items, setItems] = useState<Checkpoint[]>(INITIAL_CHECKPOINTS);
  const [pendingId, setPendingId] = useState<string | null>(null);
  const [status, setStatus] = useState('3 checkpoints available.');
  const dialogRef = useRef<HTMLDialogElement>(null);

  function requestDelete(id: string) {
    setPendingId(id);
    const dlg = dialogRef.current;
    if (dlg && !dlg.open) {
      dlg.returnValue = '';
      dlg.showModal();
    }
  }

  function handleDialogClose() {
    const dlg = dialogRef.current;
    const outcome = dlg?.returnValue ?? '';
    if (dlg) {
      dlg.returnValue = '';
    }
    if (outcome === 'delete' && pendingId) {
      setItems((prev) => prev.filter((item) => item.id !== pendingId));
      setStatus(`Deleted ${pendingId}.`);
    } else if (pendingId) {
      setStatus(`Dismissed confirmation; ${pendingId} kept.`);
    }
    setPendingId(null);
  }

  return (
    <main>
      <h1>Checkpoint Registry</h1>
      <p className="lead">
        Manage local GGUF checkpoints with native top-layer confirmation dialogs.
      </p>

      <p role="status" className="status-banner" data-testid="registry-status">
        {status}
      </p>

      <ul className="checkpoint-list">
        {items.map((cp) => (
          <li key={cp.id} className="checkpoint-row" data-testid="checkpoint-item">
            <div className="checkpoint-info">
              <strong>{cp.id}</strong>
              <span className="meta num">
                {cp.size} · Pass@1 {cp.passRate}
              </span>
            </div>
            <button
              type="button"
              className="danger"
              data-testid={`delete-${cp.id}`}
              onClick={() => requestDelete(cp.id)}
            >
              Delete
            </button>
          </li>
        ))}
      </ul>

      <dialog
        ref={dialogRef}
        className="confirm-modal"
        data-testid="confirm-dialog"
        aria-labelledby="confirm-title"
        onClose={handleDialogClose}
      >
        <h2 id="confirm-title">Delete checkpoint?</h2>
        <p>
          Permanently remove <strong>{pendingId ?? ''}</strong> from the local artifact registry.
          This action cannot be undone.
        </p>
        <form method="dialog" className="dialog-actions">
          <button
            type="submit"
            value="cancel"
            data-testid="dialog-cancel"
            autoFocus
          >
            Cancel
          </button>
          <button
            type="submit"
            value="delete"
            className="danger"
            data-testid="dialog-confirm"
          >
            Confirm delete
          </button>
        </form>
      </dialog>
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.status-banner {
  padding: 0.75rem 1rem;
  background-color: var(--bg-subtle);
  border: 1px solid var(--border);
  border-radius: 0.375rem;
  margin-block-end: 1rem;
}

.checkpoint-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.75rem;
}

.checkpoint-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 1rem;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
}

.checkpoint-info {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.meta {
  color: var(--text-muted);
  font-size: 0.9375rem;
}

dialog.confirm-modal {
  max-inline-size: min(28rem, calc(100vw - 2rem));
  padding: 1.5rem;
  border: 1px solid var(--border);
  border-radius: 0.5rem;
  background-color: var(--bg-surface);
  color: var(--text-primary);
}

dialog.confirm-modal:modal {
  overscroll-behavior: contain;
}

dialog.confirm-modal::backdrop {
  background-color: rgba(15, 23, 42, 0.55);
  overflow: hidden;
  overscroll-behavior: contain;
}

dialog.confirm-modal h2 {
  margin: 0 0 0.5rem;
  font-size: 1.25rem;
}

.dialog-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 0.5rem;
  margin-block-start: 1.25rem;
}
""",
    },
    # ------------------------------------------------------------------
    # 4. Settings Drawer Dialog (dialogs)
    # ------------------------------------------------------------------
    {
        "task_id": "settings_drawer_dialog",
        "title": "Workspace Settings Drawer",
        "category": "dialogs",
        "prompt": (
            "Build an Inference Runtime Settings Drawer using a native HTML `<dialog>` side panel in React + TypeScript.\n"
            "Requirements:\n"
            "- Semantic `<main>` with a single `<h1>` ('Local Runtime Configuration').\n"
            "- Show the active saved profile inside `[data-testid='active-summary']` (default: `Q4_K_M`, `4096` context, `KV Q8_0: Enabled`).\n"
            "- Provide an 'Inference settings' button (`data-testid='open-settings'`) that opens a native `<dialog data-testid='settings-drawer' aria-labelledby='drawer-title'>` via `showModal()` (no `role='dialog'` or `aria-modal`).\n"
            "- Inside the drawer, use a `<fieldset><legend>Quantization profile</legend>` with labeled radios (`Q4_K_M`, `Q6_K`, `Q8_0`, ids `quant-q4`, `quant-q6`, `quant-q8`), a labeled `<select id='ctx-select' data-testid='ctx-select'>` (`4096`, `8192`, `16384`), and a Save button (`data-testid='save-settings'`) plus Cancel button (`data-testid='cancel-settings'`).\n"
            "- Saving commits draft values to the active summary and closes the drawer; pressing `Escape` or clicking Cancel discards unsaved edits."
        ),
        "behavior_checks": [
            {"action": "assertText", "selector": "[data-testid='active-summary']", "contains": "Q4_K_M"},
            {"action": "click", "selector": "[data-testid='open-settings']"},
            {"action": "assertVisible", "selector": "dialog[open][data-testid='settings-drawer']"},
            {"action": "check", "selector": "#quant-q6"},
            {"action": "selectOption", "selector": "[data-testid='ctx-select']", "value": "8192"},
            {"action": "click", "selector": "[data-testid='save-settings']"},
            {"action": "assertHidden", "selector": "[data-testid='settings-drawer']"},
            {"action": "assertText", "selector": "[data-testid='active-summary']", "contains": "Q6_K"},
            {"action": "assertText", "selector": "[data-testid='active-summary']", "contains": "8192"},
            {"action": "click", "selector": "[data-testid='open-settings']"},
            {"action": "check", "selector": "#quant-q8"},
            {"action": "press", "key": "Escape"},
            {"action": "assertHidden", "selector": "[data-testid='settings-drawer']"},
            {"action": "assertText", "selector": "[data-testid='active-summary']", "contains": "Q6_K"},
        ],
        "reference_tsx": """\
import { FormEvent, useRef, useState } from 'react';

type QuantProfile = 'Q4_K_M' | 'Q6_K' | 'Q8_0';

interface RuntimeSettings {
  quant: QuantProfile;
  contextLength: string;
  kvQuant: boolean;
}

const DEFAULT_SETTINGS: RuntimeSettings = {
  quant: 'Q4_K_M',
  contextLength: '4096',
  kvQuant: true,
};

export default function App() {
  const [saved, setSaved] = useState<RuntimeSettings>(DEFAULT_SETTINGS);
  const [draft, setDraft] = useState<RuntimeSettings>(DEFAULT_SETTINGS);
  const drawerRef = useRef<HTMLDialogElement>(null);

  function openDrawer() {
    setDraft(saved);
    const dlg = drawerRef.current;
    if (dlg && !dlg.open) {
      dlg.showModal();
    }
  }

  function closeDiscard() {
    setDraft(saved);
    drawerRef.current?.close('cancel');
  }

  function handleSave(e: FormEvent) {
    e.preventDefault();
    setSaved(draft);
    drawerRef.current?.close('save');
  }

  function handleClose() {
    const dlg = drawerRef.current;
    if (dlg && dlg.returnValue !== 'save') {
      setDraft(saved);
    }
    if (dlg) {
      dlg.returnValue = '';
    }
  }

  return (
    <main>
      <h1>Local Runtime Configuration</h1>
      <p className="lead">
        Configure llama.cpp quantization and context parameters for 4 GB VRAM inference.
      </p>

      <section className="summary-card" aria-labelledby="active-heading">
        <h2 id="active-heading">Active Profile</h2>
        <dl className="summary-list" data-testid="active-summary">
          <div>
            <dt>Quantization</dt>
            <dd className="num">{saved.quant}</dd>
          </div>
          <div>
            <dt>Context length</dt>
            <dd className="num">{saved.contextLength} tokens</dd>
          </div>
          <div>
            <dt>KV Q8_0</dt>
            <dd>{saved.kvQuant ? 'Enabled' : 'Disabled'}</dd>
          </div>
        </dl>
        <button
          type="button"
          className="primary"
          data-testid="open-settings"
          onClick={openDrawer}
        >
          Inference settings
        </button>
      </section>

      <dialog
        ref={drawerRef}
        className="settings-drawer"
        data-testid="settings-drawer"
        aria-labelledby="drawer-title"
        onClose={handleClose}
      >
        <div className="drawer-header">
          <h2 id="drawer-title">Inference Settings</h2>
          <button
            type="button"
            aria-label="Close inference settings"
            onClick={closeDiscard}
          >
            Close
          </button>
        </div>

        <form onSubmit={handleSave} className="drawer-form">
          <fieldset className="radio-fieldset">
            <legend>Quantization profile</legend>
            {(
              [
                ['quant-q4', 'Q4_K_M', '1.80 GiB — fastest decode'],
                ['quant-q6', 'Q6_K', '2.41 GiB — quality default'],
                ['quant-q8', 'Q8_0', '3.12 GiB — near lossless'],
              ] as Array<[string, QuantProfile, string]>
            ).map(([id, value, desc]) => (
              <label key={id} htmlFor={id} className="radio-row">
                <input
                  id={id}
                  type="radio"
                  name="quant"
                  value={value}
                  checked={draft.quant === value}
                  onChange={() => setDraft((prev) => ({ ...prev, quant: value }))}
                />
                <span>
                  <strong>{value}</strong> ({desc})
                </span>
              </label>
            ))}
          </fieldset>

          <div className="field-group">
            <label htmlFor="ctx-select">Context window</label>
            <select
              id="ctx-select"
              data-testid="ctx-select"
              value={draft.contextLength}
              onChange={(e) => setDraft((prev) => ({ ...prev, contextLength: e.target.value }))}
            >
              <option value="4096">4096 tokens</option>
              <option value="8192">8192 tokens</option>
              <option value="16384">16384 tokens</option>
            </select>
          </div>

          <label htmlFor="kv-toggle" className="radio-row">
            <input
              id="kv-toggle"
              type="checkbox"
              checked={draft.kvQuant}
              onChange={(e) => setDraft((prev) => ({ ...prev, kvQuant: e.target.checked }))}
            />
            <span>Enable Q8_0 KV cache quantization</span>
          </label>

          <div className="drawer-footer">
            <button type="button" data-testid="cancel-settings" onClick={closeDiscard}>
              Cancel
            </button>
            <button type="submit" className="primary" data-testid="save-settings">
              Save settings
            </button>
          </div>
        </form>
      </dialog>
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.summary-card {
  padding: 1.25rem;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
}

.summary-card h2 {
  margin: 0 0 0.75rem;
  font-size: 1.125rem;
}

.summary-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 10rem), 1fr));
  gap: 0.75rem;
  margin: 0 0 1.25rem;
}

.summary-list dt {
  font-size: 0.875rem;
  color: var(--text-muted);
}

.summary-list dd {
  margin: 0.2rem 0 0;
  font-weight: 700;
}

dialog.settings-drawer {
  margin: 0 0 0 auto;
  inline-size: min(26rem, 100vw);
  max-inline-size: 100vw;
  block-size: 100dvh;
  max-block-size: 100dvh;
  padding: 1.25rem;
  border: 0;
  border-inline-start: 1px solid var(--border);
  background-color: var(--bg-surface);
  color: var(--text-primary);
}

dialog.settings-drawer[open] {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

dialog.settings-drawer:modal {
  overscroll-behavior: contain;
}

dialog.settings-drawer::backdrop {
  background-color: rgba(15, 23, 42, 0.5);
  overflow: hidden;
  overscroll-behavior: contain;
}

.drawer-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  border-block-end: 1px solid var(--border);
  padding-block-end: 0.75rem;
}

.drawer-header h2 {
  margin: 0;
  font-size: 1.25rem;
}

.drawer-form {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  flex: 1;
}

.radio-fieldset {
  border: 1px solid var(--border);
  border-radius: 0.375rem;
  padding: 0.75rem 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.radio-fieldset legend {
  font-weight: 600;
  padding-inline: 0.35rem;
}

.radio-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  min-block-size: 2.5rem;
  cursor: pointer;
}

.radio-row input {
  inline-size: 1.25rem;
  block-size: 1.25rem;
  accent-color: var(--accent);
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.field-group select {
  min-block-size: 2.75rem;
  padding: 0.5rem 0.75rem;
  border: 1px solid var(--border);
  border-radius: 0.375rem;
  background-color: var(--bg-surface);
}

.drawer-footer {
  margin-block-start: auto;
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 0.5rem;
  padding-block-start: 1rem;
  border-block-start: 1px solid var(--border);
}
""",
    },
    # ------------------------------------------------------------------
    # 5. Multi-Field Validated Deployment Form (forms)
    # ------------------------------------------------------------------
    {
        "task_id": "validated_deployment_form",
        "title": "Multi-Field Validated Deployment Form",
        "category": "forms",
        "prompt": (
            "Build a Multi-Field Validated Model Deployment Form in React + TypeScript.\n"
            "Requirements:\n"
            "- Semantic `<main>` with a single `<h1>` ('Register Model Endpoint').\n"
            "- Wrap inputs in `<form noValidate>` with explicit `<label htmlFor>` elements:\n"
            "  1. Model slug (`id='model-slug'`, `data-testid='input-slug'`, required, lowercase alphanumeric + hyphens, min 3 chars).\n"
            "  2. Endpoint URL (`id='endpoint-url'`, `data-testid='input-url'`, required, must start with `https://` or `http://127.0.0.1`).\n"
            "  3. Max tokens (`id='max-tokens'`, `data-testid='input-tokens'`, required integer between 128 and 8192).\n"
            "- Do NOT display validation errors on initial load. Validate on submit (and blur if touched), clear errors on input once valid.\n"
            "- On failed submit: set `aria-invalid='true'`, connect errors via `aria-describedby`, render error messages in `[data-testid='error-slug']` / `[data-testid='error-url']` / `[data-testid='error-tokens']`, and focus the first invalid field.\n"
            "- On valid submit: clear errors and display a confirmation inside `<div role='status' data-testid='deploy-status'>` containing the submitted slug."
        ),
        "behavior_checks": [
            {"action": "assertCount", "selector": "[data-testid='error-slug']", "count": 0},
            {"action": "click", "selector": "[data-testid='submit-deploy']"},
            {"action": "assertAttr", "selector": "[data-testid='input-slug']", "attr": "aria-invalid", "value": "true"},
            {"action": "assertVisible", "selector": "[data-testid='error-slug']"},
            {"action": "assertVisible", "selector": "[data-testid='error-url']"},
            {"action": "assertFocused", "selector": "[data-testid='input-slug']"},
            {"action": "fill", "selector": "[data-testid='input-slug']", "value": "motif-ui-4b"},
            {"action": "fill", "selector": "[data-testid='input-url']", "value": "ftp://invalid"},
            {"action": "fill", "selector": "[data-testid='input-tokens']", "value": "2048"},
            {"action": "click", "selector": "[data-testid='submit-deploy']"},
            {"action": "assertCount", "selector": "[data-testid='error-slug']", "count": 0},
            {"action": "assertVisible", "selector": "[data-testid='error-url']"},
            {"action": "fill", "selector": "[data-testid='input-url']", "value": "http://127.0.0.1:8080/v1"},
            {"action": "click", "selector": "[data-testid='submit-deploy']"},
            {"action": "assertCount", "selector": "[data-testid='error-url']", "count": 0},
            {"action": "assertText", "selector": "[data-testid='deploy-status']", "contains": "motif-ui-4b"},
        ],
        "reference_tsx": r"""
import { FormEvent, useRef, useState } from 'react';

interface FormErrors {
  slug?: string;
  url?: string;
  tokens?: string;
}

function validateValues(slug: string, url: string, tokens: string): FormErrors {
  const errors: FormErrors = {};
  if (!/^[a-z0-9][a-z0-9-]{2,47}$/.test(slug.trim())) {
    errors.slug = 'Enter 3-48 lowercase letters, numbers, or hyphens.';
  }
  const trimmedUrl = url.trim();
  if (!/^https:\/\/.+|^http:\/\/127\.0\.0\.1(?::\d+)?(?:\/.*)?$/.test(trimmedUrl)) {
    errors.url = 'Endpoint must start with https:// or http://127.0.0.1.';
  }
  const parsed = Number.parseInt(tokens.trim(), 10);
  if (!Number.isFinite(parsed) || String(parsed) !== tokens.trim() || parsed < 128 || parsed > 8192) {
    errors.tokens = 'Enter a whole number between 128 and 8192.';
  }
  return errors;
}

export default function App() {
  const [slug, setSlug] = useState('');
  const [url, setUrl] = useState('');
  const [tokens, setTokens] = useState('1024');
  const [errors, setErrors] = useState<FormErrors>({});
  const [receipt, setReceipt] = useState('');

  const slugRef = useRef<HTMLInputElement>(null);
  const urlRef = useRef<HTMLInputElement>(null);
  const tokensRef = useRef<HTMLInputElement>(null);

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const nextErrors = validateValues(slug, url, tokens);
    setErrors(nextErrors);
    if (nextErrors.slug) {
      slugRef.current?.focus();
      setReceipt('');
      return;
    }
    if (nextErrors.url) {
      urlRef.current?.focus();
      setReceipt('');
      return;
    }
    if (nextErrors.tokens) {
      tokensRef.current?.focus();
      setReceipt('');
      return;
    }
    setReceipt(`Registered endpoint "${slug.trim()}" at ${url.trim()} (${tokens.trim()} max tokens).`);
  }

  return (
    <main>
      <h1>Register Model Endpoint</h1>
      <p className="lead">
        Validate endpoint metadata before dispatching evaluation jobs.
      </p>

      <form noValidate onSubmit={handleSubmit} className="deploy-form">
        <div className="field">
          <label htmlFor="model-slug">
            Model slug <span aria-hidden="true">*</span>
          </label>
          <input
            ref={slugRef}
            id="model-slug"
            name="slug"
            type="text"
            required
            autoCorrect="off"
            autoCapitalize="none"
            spellCheck={false}
            data-testid="input-slug"
            value={slug}
            aria-invalid={errors.slug ? 'true' : undefined}
            aria-describedby={errors.slug ? 'slug-help slug-err' : 'slug-help'}
            onChange={(e) => {
              const next = e.target.value;
              setSlug(next);
              if (errors.slug && !validateValues(next, url, tokens).slug) {
                setErrors((prev) => ({ ...prev, slug: undefined }));
              }
            }}
          />
          <span id="slug-help" className="hint">
            Lowercase letters, digits, and hyphens (e.g. motif-ui-4b).
          </span>
          {errors.slug && (
            <span id="slug-err" className="field-error" data-testid="error-slug">
              Error: {errors.slug}
            </span>
          )}
        </div>

        <div className="field">
          <label htmlFor="endpoint-url">
            Inference endpoint URL <span aria-hidden="true">*</span>
          </label>
          <input
            ref={urlRef}
            id="endpoint-url"
            name="url"
            type="url"
            required
            autoCorrect="off"
            autoCapitalize="none"
            spellCheck={false}
            data-testid="input-url"
            value={url}
            aria-invalid={errors.url ? 'true' : undefined}
            aria-describedby={errors.url ? 'url-help url-err' : 'url-help'}
            onChange={(e) => {
              const next = e.target.value;
              setUrl(next);
              if (errors.url && !validateValues(slug, next, tokens).url) {
                setErrors((prev) => ({ ...prev, url: undefined }));
              }
            }}
          />
          <span id="url-help" className="hint">
            HTTPS remote endpoint or local http://127.0.0.1 server.
          </span>
          {errors.url && (
            <span id="url-err" className="field-error" data-testid="error-url">
              Error: {errors.url}
            </span>
          )}
        </div>

        <div className="field">
          <label htmlFor="max-tokens">
            Max completion tokens <span aria-hidden="true">*</span>
          </label>
          <input
            ref={tokensRef}
            id="max-tokens"
            name="tokens"
            type="text"
            inputMode="numeric"
            required
            data-testid="input-tokens"
            value={tokens}
            aria-invalid={errors.tokens ? 'true' : undefined}
            aria-describedby={errors.tokens ? 'tokens-help tokens-err' : 'tokens-help'}
            onChange={(e) => {
              const next = e.target.value;
              setTokens(next);
              if (errors.tokens && !validateValues(slug, url, next).tokens) {
                setErrors((prev) => ({ ...prev, tokens: undefined }));
              }
            }}
          />
          <span id="tokens-help" className="hint">
            Integer between 128 and 8192.
          </span>
          {errors.tokens && (
            <span id="tokens-err" className="field-error" data-testid="error-tokens">
              Error: {errors.tokens}
            </span>
          )}
        </div>

        <button type="submit" className="primary" data-testid="submit-deploy">
          Register endpoint
        </button>
      </form>

      <div role="status" className="receipt" data-testid="deploy-status">
        {receipt}
      </div>
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.deploy-form {
  max-inline-size: 34rem;
  padding: 1.25rem;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  margin-block-end: 1.25rem;
}

.field label {
  font-weight: 600;
}

.field input {
  font-size: max(1rem, 1em);
  min-block-size: 2.75rem;
  padding: 0.6rem 0.75rem;
  border: 1px solid var(--border);
  border-radius: 0.375rem;
  background-color: var(--bg-surface);
  inline-size: 100%;
}

.field input[aria-invalid='true'] {
  border-color: var(--danger);
  border-width: 2px;
}

.hint {
  font-size: 0.875rem;
  color: var(--text-muted);
}

.field-error {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--danger);
  background-color: var(--danger-bg);
  padding: 0.35rem 0.5rem;
  border-radius: 0.25rem;
}

.receipt {
  margin-block-start: 1rem;
  font-weight: 600;
  color: var(--success);
}
""",
    },
    # ------------------------------------------------------------------
    # 6. Interactive Inference Cost & VRAM Pricing Calculator (forms)
    # ------------------------------------------------------------------
    {
        "task_id": "inference_pricing_calculator",
        "title": "Interactive Inference Pricing Calculator",
        "category": "forms",
        "prompt": (
            "Build an Interactive Inference Cost & VRAM Calculator in React + TypeScript.\n"
            "Requirements:\n"
            "- Semantic `<main>` with a single `<h1>` ('Inference Cost & VRAM Estimator').\n"
            "- `<fieldset><legend>Compute tier</legend>` with 3 radio buttons: `Local 4GB` (`id='tier-local'`, $0/1k req), `Cloud T4` (`id='tier-t4'`, $0.18/1k req), `Dedicated A10G` (`id='tier-a10g'`, $0.42/1k req). Default: `Local 4GB`.\n"
            "- Labeled numeric/range input (`id='req-volume'`, `data-testid='req-volume'`) for monthly requests in thousands (default `100`, range `10`..`1000`).\n"
            "- Labeled checkbox (`id='kv-q8'`, `data-testid='kv-q8'`) for 'Enable Q8_0 KV Cache' (default unchecked; when checked, reduces estimated VRAM from `3.35 GiB` to `2.89 GiB`).\n"
            "- Display live monthly cost in `[data-testid='monthly-cost']` (e.g. `$0.00`, `$18.00`, `$90.00`) and estimated VRAM in `[data-testid='est-vram']` with `tabular-nums`."
        ),
        "behavior_checks": [
            {"action": "assertText", "selector": "[data-testid='monthly-cost']", "contains": "$0.00"},
            {"action": "assertText", "selector": "[data-testid='est-vram']", "contains": "3.35 GiB"},
            {"action": "check", "selector": "#tier-t4"},
            {"action": "assertText", "selector": "[data-testid='monthly-cost']", "contains": "$18.00"},
            {"action": "fill", "selector": "[data-testid='req-volume']", "value": "500"},
            {"action": "assertText", "selector": "[data-testid='monthly-cost']", "contains": "$90.00"},
            {"action": "check", "selector": "[data-testid='kv-q8']"},
            {"action": "assertText", "selector": "[data-testid='est-vram']", "contains": "2.89 GiB"},
        ],
        "reference_tsx": """\
import { useState } from 'react';

type TierKey = 'local' | 't4' | 'a10g';

const TIERS: Record<TierKey, { label: string; ratePer1k: number; baseVram: number }> = {
  local: { label: 'Local 4GB GPU', ratePer1k: 0, baseVram: 3.35 },
  t4: { label: 'Cloud T4', ratePer1k: 0.18, baseVram: 3.35 },
  a10g: { label: 'Dedicated A10G', ratePer1k: 0.42, baseVram: 3.35 },
};

export default function App() {
  const [tier, setTier] = useState<TierKey>('local');
  const [thousands, setThousands] = useState<number>(100);
  const [kvQ8, setKvQ8] = useState<boolean>(false);

  const cfg = TIERS[tier];
  const monthlyCost = Math.max(0, thousands) * cfg.ratePer1k;
  const estVram = kvQ8 ? cfg.baseVram - 0.46 : cfg.baseVram;

  return (
    <main>
      <h1>Inference Cost &amp; VRAM Estimator</h1>
      <p className="lead">
        Estimate monthly deployment spend and dedicated VRAM across local and cloud tiers.
      </p>

      <div className="calc-grid">
        <form className="calc-controls" onSubmit={(e) => e.preventDefault()}>
          <fieldset className="tier-fieldset">
            <legend>Compute tier</legend>
            {(
              [
                ['tier-local', 'local', 'Local 4GB ($0.00 / 1k req)'],
                ['tier-t4', 't4', 'Cloud T4 ($0.18 / 1k req)'],
                ['tier-a10g', 'a10g', 'Dedicated A10G ($0.42 / 1k req)'],
              ] as Array<[string, TierKey, string]>
            ).map(([id, key, text]) => (
              <label key={id} htmlFor={id} className="choice-row">
                <input
                  id={id}
                  type="radio"
                  name="tier"
                  value={key}
                  checked={tier === key}
                  onChange={() => setTier(key)}
                />
                <span>{text}</span>
              </label>
            ))}
          </fieldset>

          <div className="field-block">
            <label htmlFor="req-volume">Monthly volume (thousands of requests)</label>
            <input
              id="req-volume"
              data-testid="req-volume"
              type="number"
              min={10}
              max={1000}
              step={10}
              value={thousands}
              onChange={(e) => {
                const n = Number.parseFloat(e.target.value);
                setThousands(Number.isFinite(n) ? n : 0);
              }}
            />
          </div>

          <label htmlFor="kv-q8" className="choice-row">
            <input
              id="kv-q8"
              data-testid="kv-q8"
              type="checkbox"
              checked={kvQ8}
              onChange={(e) => setKvQ8(e.target.checked)}
            />
            <span>Enable Q8_0 KV Cache (-0.46 GiB VRAM)</span>
          </label>
        </form>

        <section className="calc-output" aria-labelledby="estimate-heading">
          <h2 id="estimate-heading">Live Estimate</h2>
          <dl className="estimate-dl">
            <div>
              <dt>Estimated monthly cost</dt>
              <dd className="big-num num" data-testid="monthly-cost">
                ${monthlyCost.toFixed(2)}
              </dd>
            </div>
            <div>
              <dt>Dedicated VRAM footprint</dt>
              <dd className="big-num num" data-testid="est-vram">
                {estVram.toFixed(2)} GiB
              </dd>
            </div>
            <div>
              <dt>Selected tier</dt>
              <dd>{cfg.label}</dd>
            </div>
          </dl>
        </section>
      </div>
    </main>
  );
}
""",
        "reference_css": BASE_TOKENS_CSS
        + """
.calc-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr));
  gap: 1.25rem;
}

.calc-controls,
.calc-output {
  padding: 1.25rem;
  background-color: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
}

.calc-controls {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.tier-fieldset {
  border: 1px solid var(--border);
  border-radius: 0.375rem;
  padding: 0.75rem 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.tier-fieldset legend {
  font-weight: 600;
  padding-inline: 0.35rem;
}

.choice-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  min-block-size: 2.5rem;
  cursor: pointer;
}

.choice-row input {
  inline-size: 1.25rem;
  block-size: 1.25rem;
  accent-color: var(--accent);
}

.field-block {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.field-block label {
  font-weight: 600;
}

.field-block input {
  font-size: max(1rem, 1em);
  min-block-size: 2.75rem;
  padding: 0.5rem 0.75rem;
  border: 1px solid var(--border);
  border-radius: 0.375rem;
  background-color: var(--bg-surface);
}

.calc-output h2 {
  margin: 0 0 1rem;
  font-size: 1.125rem;
}

.estimate-dl {
  margin: 0;
  display: grid;
  gap: 1rem;
}

.estimate-dl dt {
  font-size: 0.875rem;
  color: var(--text-muted);
}

.estimate-dl dd {
  margin: 0.15rem 0 0;
}

.big-num {
  font-size: 1.75rem;
  font-weight: 700;
  color: var(--accent);
}
""",
    },
]
