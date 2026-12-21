# Cairn `Motif-UI` (`CAIRN-TR-2026-04`)

> **Deterministic Frontend Compiler + Headless Chrome Verifier & Benchmark Suite for compact multimodal UI models (`2B–4B`, Apache-2.0).**

[![Lab](https://img.shields.io/badge/Lab-Cairn%20AI-111111?style=flat-square)](https://cairnlab.cv)
[![Hub](https://img.shields.io/badge/Hugging%20Face-CairnLab-FFD21E?style=flat-square)](https://huggingface.co/CairnLab)
[![License](https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square)](LICENSE)

## Why `Motif-UI`?

Small local multimodal and coding models (`Qwen/Qwen3.5-4B`, `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it`) frequently emit React/CSS code that looks plausible in a chat window yet fails in production browsers: TypeScript type mismatches, uncaught runtime exceptions, horizontal overflow on `390×844` mobile screens, unreadable WCAG contrast ratios, broken keyboard/dialog semantics, or decorative AI-slop stacking.

**`cairn-motif-ui`** provides a fast, deterministic, compiler-and-browser-in-the-loop verification harness and dense RLVR reward signal:

1. **Zero-Download Local Browser Harness ([`harness/verify_ui.mjs`](harness/verify_ui.mjs)):**
   - Runs strict TypeScript (`tsc --noEmit` via the TypeScript Compiler API) + real production bundling (`vite build` + `@vitejs/plugin-react`) inside an isolated ephemeral workspace reusing `harness/node_modules`.
   - Serves `dist/` over localhost and audits both **Desktop (`1440×900`)** and **Mobile (`390×844`)** viewports in system Chrome via `playwright-core` (no Playwright browser binary download).
   - Evaluates **6 orthogonal quality dimensions** + deterministic Playwright user interactions (**137 assertions across 12 tasks**):
     - `typecheck_ok && build_ok` (`+0.20`, gated — `0.00` total on failure)
     - `runtime_clean` (`+0.15` — zero `console.error`, uncaught `pageerror`, failed HTTP requests, or empty mount)
     - `responsive_clean` (`+0.15` — zero horizontal overflow `scrollWidth <= innerWidth + 1` on Desktop and Mobile)
     - `wcag_contrast_clean` (`+0.15` — walks every visible text node, alpha-composites effective backgrounds, verifies WCAG 2.1 AA `>= 4.5:1` normal / `>= 3.0:1` large)
     - `a11y_clean` (`+0.10` — semantic `<main>`, single visible `<h1>`, labeled form controls, `>= 24×24px` interactive targets, no redundant `role="dialog"` / `aria-modal` on native `<dialog>`, no positive `tabindex`)
     - `anti_slop_clean` (`+0.10` — evidence-backed checks for placeholder/lorem ipsum copy, decorative stacking combos of gradient-text + blur-glass + glow, missing `alt`/broken `<img>`, zero-size or empty `<svg>`)
     - `behavior_passed` (`+0.15` — task-specific Playwright interactions: sorting, filtering, native `<dialog>` `Escape` & `returnValue`, form validation + focus routing, keyboard tab navigation, live regions; awarded only when build and runtime pass)
2. **12 Production-Grade UI Tasks ([`src/motif_ui/tasks.py`](src/motif_ui/tasks.py)):**
   - Balanced across **6 categories** (`tables`, `dialogs`, `forms`, `dashboards`, `navigation`, `telemetry`), each paired with a clean Modern-Web-Guidance-compliant React + TypeScript reference solution (`color-scheme: light dark`, `light-dark()` tokens, `@container` responsive tables, native `<dialog>`).
   - **Verified `12/12` (`100.0%`, `shaped_reward = 1.0000`)** in **`26.56s`** total batch time (~`2.21s/task`) and `3.12s/task` single-shot on Node `v22.17.1`, TypeScript `5.9.3`, Vite `6.4.6`, and Chrome `145.0.7632.160`.
3. **Dual-Backend Evaluation Runner ([`scripts/eval_ui.py`](scripts/eval_ui.py)):**
   - Evaluates Hugging Face Transformers checkpoints (`Qwen/Qwen3.5-4B`, `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it`, plus optional LoRA adapters) AND OpenAI-compatible local `llama-server` endpoints, writing `cairn.trace.v1` JSONL traces and Markdown summaries.

## Quickstart

```bash
# 1. Install Node harness dependencies (playwright-core uses system Chrome, no browser download)
cd harness && npm install && cd ..

# 2. Run the full end-to-end pytest suite (12/12 references + 6 defect-catching negative tests)
PYTHONPATH=src pytest -v

# 3. Verify built-in reference baseline and emit cairn.trace.v1 traces + summary.md
PYTHONPATH=src python scripts/eval_ui.py --reference-baseline --out-dir runs/reference_baseline

# 4. Evaluate a local OpenAI-compatible llama-server endpoint (with optional 1-turn self-repair)
PYTHONPATH=src python scripts/eval_ui.py \
  --openai-base-url http://127.0.0.1:8080/v1 \
  --models Qwen/Qwen3.5-4B \
  --repair-turns 1 \
  --out-dir runs/qwen35_4b_local

# 5. Evaluate ungated Apache-2.0 Hugging Face candidates on GPU
PYTHONPATH=src python scripts/eval_ui.py \
  --models Qwen/Qwen3.5-4B google/gemma-4-E2B-it google/gemma-4-E4B-it \
  --out-dir runs/hf_baseline_showdown
```

## Reports
- Human-readable Technical Report: [`REPORT.md`](REPORT.md) (`CAIRN-TR-2026-04`)
- Machine-readable JSON for `cairnlab.cv`: [`report.json`](report.json)
