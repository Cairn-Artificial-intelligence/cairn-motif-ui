# CAIRN-TR-2026-04 — `Motif-UI`: Compiler- & Browser-Verified Frontend Suite for Compact Multimodal Models (`2B–4B`)

**Status:** **PHASE 1.3 HARNESS VERIFIED (`12/12` Reference Pass@1, `22/22` Pytest Clean) + FIRST LOCAL `Qwen3.5-4B-Q4_K_M` BASELINE COMPLETE**  
**Lab:** [Cairn Artificial Intelligence](https://cairnlab.cv) · **Hub:** [huggingface.co/CairnLab](https://huggingface.co/CairnLab)

---

## 1. Objective

Establish a fast, deterministic, zero-human-in-the-loop **Frontend Compiler + Headless Browser Verifier** and **12-task UI benchmark** (`cairn-motif-ui`) to evaluate and RLVR-train compact, Apache-2.0, consumer-GPU-friendly multimodal UI models (`Qwen/Qwen3.5-4B`, `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it`).

Unlike screenshot-only aesthetics judges or static regex linters, `Motif-UI` compiles, bundles, renders, audits, and **interactively exercises** every candidate React + TypeScript application inside a real Chromium engine across both Desktop (`1440×900`) and Mobile (`390×844`) viewports.

---

## 2. Verifier Architecture & Dense RLVR Reward

### Toolchain Verified
- **Runtime:** Node `v22.17.1`, `npm 11.16.0`, Python `3.11.9` (`pytest 9.2.0`)
- **Frontend Stack:** React `19.1+`, TypeScript `5.9.3` (strict Compiler API), Vite `6.4.6` (`@vitejs/plugin-react`), `playwright-core 1.52+`
- **Browser Engine:** Local system Google Chrome `145.0.7632.160` (`headless: true`, zero Playwright browser downloads)
- **Workspace Isolation:** Ephemeral workspace under `harness/.work/<run-id>/` inheriting `harness/node_modules` directly (zero symlinks, automatic teardown)

### Dense Shaped RLVR Reward (`[0.0, 1.0]`)

| Component | Weight | Verification Criterion |
|---|---:|---|
| Gate (`typecheck_ok && build_ok`) | `+0.20` (`0.00` total if failed) | Strict `tsc --noEmit` (`strict: true`, 0 errors) + real `vite build` emitting `dist/index.html` |
| `runtime_clean` | `+0.15` | 0 `console.error`, 0 uncaught `pageerror`, 0 HTTP `>= 400` / failed requests, non-empty `#root` across both viewports & interactions |
| `responsive_clean` | `+0.15` | `document.documentElement.scrollWidth <= window.innerWidth + 1` on **both** Desktop (`1440×900`) and Mobile (`390×844`) |
| `wcag_contrast_clean` | `+0.15` | Walks visible text nodes & form controls, alpha-composites effective backgrounds (including CSS Color 4 via 1×1 canvas fallback), enforces WCAG 2.1 AA (`>= 4.5:1` normal, `>= 3.0:1` large `>= 24px` or `>= 18.66px` bold) |
| `a11y_clean` | `+0.10` | Visible `<main>` landmark, single visible `<h1>`, labeled form controls (`<label for>` / `aria-label` / `aria-labelledby`), named buttons, `>= 24×24px` interactive targets, no redundant `role="dialog"` / `aria-modal` on native `<dialog>`, no positive `tabindex` |
| `anti_slop_clean` | `+0.10` | Evidence-backed audit flagging placeholder/lorem copy, decorative stacking (`gradient-text` + `blur-glass` + colored `glow` combos), `<img>` missing `alt` or broken, and zero-size / empty `<svg>` |
| `behavior_passed` | `+0.15` *(gated on `runtime_clean`)* | Executes deterministic Playwright interaction sequences (clicks, typing, sorting, filtering, `<dialog>` `Escape` + `returnValue`, focus routing, keyboard tab arrows, `aria-live` checks) with web-first async polling |
| **Total** | **`1.00`** | Exact sum (`round(reward, 4)`) |

---

## 3. Cairn Motif-UI 12-Task Suite & Verified Reference Timings

All 12 reference solutions follow **Modern Web Guidance** (`<meta name="color-scheme" content="light dark">`, `:root { color-scheme: light dark; }`, `light-dark()` + `prefers-color-scheme` fallbacks, `@container` responsive tables, native `<dialog>` with `overscroll-behavior: contain`, accessible validation and ARIA live patterns).

- **Batch Throughput (`verify_ui_batch`, shared Chrome + TS lib cache):** **`26.56s` total** for all 12 tasks (**`2.21s/task`**).
- **Single-Shot CLI (`verify_ui_candidate` via `eval_ui.py --reference-baseline`):** **`12/12 PASS (100.0%)`**, **`shaped_reward = 1.0000`**, mean **`3,118 ms/task`**, **`137`** deterministic Playwright behavioral assertions verified.

| # | Task ID | Category | Assertions | TSC (ms) | Vite Build (ms) | Chrome D+M+Beh (ms) | Total (ms) | Reward |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | `sortable_benchmark_table` | `tables` | 12 | 891 | 708 | 1,505 | 3,109 | **1.00** |
| 2 | `diff_comparison_view` | `tables` | 10 | 907 | 714 | 1,549 | 3,190 | **1.00** |
| 3 | `native_confirm_dialog` | `dialogs` | 14 | 889 | 761 | 1,537 | 3,196 | **1.00** |
| 4 | `settings_drawer_dialog` | `dialogs` | 14 | 878 | 769 | 1,571 | 3,225 | **1.00** |
| 5 | `validated_deployment_form` | `forms` | 16 | 819 | 794 | 1,529 | 3,145 | **1.00** |
| 6 | `inference_pricing_calculator` | `forms` | 8 | 829 | 761 | 1,447 | 3,041 | **1.00** |
| 7 | `live_telemetry_cards` | `dashboards` | 9 | 857 | 755 | 1,455 | 3,077 | **1.00** |
| 8 | `empty_error_retry_view` | `dashboards` | 9 | 897 | 764 | 1,477 | 3,143 | **1.00** |
| 9 | `keyboard_tab_panel` | `navigation` | 15 | 808 | 720 | 1,437 | 2,970 | **1.00** |
| 10 | `command_search_filter` | `navigation` | 10 | 862 | 721 | 1,488 | 3,075 | **1.00** |
| 11 | `filterable_log_inspector` | `telemetry` | 9 | 846 | 720 | 1,479 | 3,048 | **1.00** |
| 12 | `toast_notification_queue` | `telemetry` | 11 | 886 | 772 | 1,530 | 3,192 | **1.00** |

---

## 4. Negative Verification Coverage (`6/6` Defect Detectors Verified)

Every negative detector in [`tests/test_motif_ui.py`](tests/test_motif_ui.py) passed end-to-end against real `tsc`, `vite build`, and headless Chrome:
1. **TypeScript Compile Error (`TS2322`):** Fails at typecheck gate (`typecheck_ok=False`, `build_ok=False`, `shaped_reward=0.0`).
2. **Mobile Horizontal Overflow (`920px` element on `390px` viewport):** Caught strictly on mobile (`responsive_clean=False`, `mobile.overflow=True`).
3. **WCAG 2.1 AA Contrast Failure (`#cbd5e1` on `#ffffff`):** Computed ratio `< 4.5`, flagged with selector, text snippet, and composited RGB (`wcag_contrast_clean=False`).
4. **Uncaught Runtime Exception on Mount:** Caught via `pageerror` + empty `#root`, gating `behavior_passed=False` (`shaped_reward < 0.70`).
5. **Anti-Slop Placeholder Copy & Decorative Stacking:** Flags `Lorem ipsum` + `gradient-text` / `backdrop-filter: blur` / neon `box-shadow` glow + zero-size `<svg>` (`anti_slop_clean=False`).
6. **Accessibility Regressions:** Catches unlabeled `<input>`, positive `tabIndex={3}`, and redundant `role="dialog"` + `aria-modal="true"` on native `<dialog>` (`a11y_clean=False`).

---

## 5. Subtle Engineering Findings
- **WHATWG `<dialog>` Async `close` Event Timing:** Per HTML spec, `dialog.close()` / `Escape` removes the `open` attribute synchronously while queuing the `close` DOM event asynchronously on the next task. Early synchronous assertions raced ahead of React's `onClose` handler; adding 25 ms web-first polling (`waitForAssertion`) in `verify_ui.mjs` eliminated all race conditions while adding zero overhead when assertions already match.
- **Zero-False-Positive Glow vs. Elevation Shadows:** Separating colored/high-spread neon glows (chroma `>= 40` with blur `>= 18px`) from neutral elevation shadows avoids false positives on clean modal dialogs while reliably rejecting decorative AI-slop stacking.

---

## 6. First Verified Local Baseline: `Qwen3.5-4B-Q4_K_M` (`RTX 3050m 4 GB`, `llama.cpp b13559 CUDA 13.5`)

Run ID: `motif-ui-20261225T083421Z` (`8K Q8_0 KV`, `-fa on`, `--reasoning on --reasoning-format deepseek --reasoning-budget -1`, `max_new_tokens=4096`, `temperature=0.0`, `repair_turns=1`, Chrome `145` headless).

| Variant | N | Pass@1 | TSC | Build | Runtime | Resp | WCAG AA | A11y | Anti-Slop | Behavior | Mean Reward |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Qwen3.5-4B-Q4_K_M` (Raw) | 12 | **0.0%** | 33.3% | 33.3% | 25.0% | 33.3% | 25.0% | 0.0% | 33.3% | 0.0% | **0.2250** |
| `Qwen3.5-4B-Q4_K_M` (`+R1` Compiler+Playwright) | 12 | **0.0%** | **66.7%** | **66.7%** | **66.7%** | **66.7%** | **66.7%** | **50.0%** | **66.7%** | **8.3%** | **0.5625** (`+0.3375`) |

- **Per-Task Breakdown (Raw → R1):** `diff_comparison_view` (`0.60 → 0.85`), `settings_drawer_dialog` (`0.75 → 0.90`, `a11y_fail`), `validated_deployment_form` (`0.75 → 0.85`), `inference_pricing_calculator` (`0.00 → 0.85`), `live_telemetry_cards` (`0.60 → 0.75`), `keyboard_tab_panel` (`0.00 → 0.85`), `command_search_filter` (`0.00 → 0.85`), `toast_notification_queue` (`0.00 → 0.85`), `sortable_benchmark_table` (`0.00 empty_code → 0.00 TS`), `empty_error_retry_view` (`0.00 empty_code → 0.00 empty_code`), `filterable_log_inspector` (`0.00 empty_code → 0.00 empty_code`), `native_confirm_dialog` (`0.00 TS → 0.00 TS`).
- **Key Empirical Findings:**
  1. **Substantial RLVR Headroom:** Base `Qwen3.5-4B` has `0.0%` strict Pass@1, yet 1 deterministic `tsc + Playwright` feedback turn **doubles** compiling/responsive/WCAG/anti-slop apps (`33.3% → 66.7%`) and jumps `Mean Reward` **`2.5×` (`0.2250 → 0.5625`)** — confirming `cairn-motif-ui` provides dense, learnable RLVR signal.
  2. **Overthinking Exhaustion:** Mean generation hit **`4,039.2 / 4,096` tok** with `--reasoning-budget -1`; `empty_code` on 3 tasks happened when thinking/verbosity exhausted the `4,096` token budget (`empty_error_retry_view` emitted `raw=0` answer chars). Next evals should benchmark `--reasoning-budget 1024`.
  3. **Hardware Spillover Gate (Honest):** While standalone `8K Q8_0 KV` (`86.0 MiB` Shared Δ) and `4K Q8_0 KV` (`87.2 MiB` Shared Δ) stay `true_full_gpu=true`, running **headless Chrome concurrently** on a 4 GB laptop pushed WDDM Shared GPU Memory Δ to **`205.2 MiB` (`peak_dedicated=3,768 MiB`, `29.2 tok/s`)** — flagged honestly as `true_full_gpu=false`.

## 7. Next Phase: Remaining Model Baselines & RLVR
Target ungated Apache-2.0 compact models queued for comparison on the exact same 12-task suite:
- `google/gemma-4-E2B-it`
- `google/gemma-4-E4B-it`
- `CairnLab/motif-4b` (post-trained `Qwen/Qwen3.5-4B` + `cairn-motif-ui` RLVR)
