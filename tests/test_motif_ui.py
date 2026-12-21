"""End-to-end verification tests for Cairn Motif-UI (tsc + vite build + headless Chrome)."""

from __future__ import annotations

import time
import pytest

from motif_ui.tasks import UI_BENCHMARK_TASKS, get_task_by_id
from motif_ui.verifier import (
    UiVerificationResult,
    compute_shaped_ui_reward,
    extract_ui_code_blocks,
    verify_ui_batch,
    verify_ui_candidate,
)


def test_task_inventory_has_12_tasks_across_6_categories() -> None:
    assert len(UI_BENCHMARK_TASKS) == 12
    categories = {t.category for t in UI_BENCHMARK_TASKS}
    assert categories == {"tables", "dialogs", "forms", "dashboards", "navigation", "telemetry"}
    ids = [t.task_id for t in UI_BENCHMARK_TASKS]
    assert len(set(ids)) == 12


def test_reward_math_exact_weights() -> None:
    # Build or typecheck failure always gives 0.0
    assert (
        compute_shaped_ui_reward(
            typecheck_ok=False,
            build_ok=True,
            runtime_clean=True,
            responsive_clean=True,
            wcag_contrast_clean=True,
            a11y_clean=True,
            anti_slop_clean=True,
            behavior_passed=True,
        )
        == 0.0
    )
    assert (
        compute_shaped_ui_reward(
            typecheck_ok=True,
            build_ok=False,
            runtime_clean=True,
            responsive_clean=True,
            wcag_contrast_clean=True,
            a11y_clean=True,
            anti_slop_clean=True,
            behavior_passed=True,
        )
        == 0.0
    )
    # Full pass sums cleanly to exact 1.0
    assert (
        compute_shaped_ui_reward(
            typecheck_ok=True,
            build_ok=True,
            runtime_clean=True,
            responsive_clean=True,
            wcag_contrast_clean=True,
            a11y_clean=True,
            anti_slop_clean=True,
            behavior_passed=True,
        )
        == 1.0
    )
    # Behavior bonus is gated on runtime_clean
    assert (
        compute_shaped_ui_reward(
            typecheck_ok=True,
            build_ok=True,
            runtime_clean=False,
            responsive_clean=True,
            wcag_contrast_clean=True,
            a11y_clean=True,
            anti_slop_clean=True,
            behavior_passed=True,
        )
        == 0.70
    )


def test_extract_ui_code_blocks_strips_think_and_extracts_tsx_css() -> None:
    raw = """\
<think>Let us plan semantic HTML and WCAG AA colors.</think>
Here is the implementation:
```tsx
export default function App() {
  return <main><h1>Hello</h1></main>;
}
```
```css
:root { color-scheme: light dark; }
```
"""
    tsx, css = extract_ui_code_blocks(raw)
    assert "export default function App()" in tsx
    assert "color-scheme: light dark;" in css


@pytest.fixture(scope="module")
def all_12_reference_results() -> dict[str, UiVerificationResult]:
    t0 = time.perf_counter()
    items = [task.to_verifier_item() for task in UI_BENCHMARK_TASKS]
    results = verify_ui_batch(items)
    elapsed = time.perf_counter() - t0
    assert elapsed < 60.0, f"Batch verification of all 12 tasks exceeded 60s budget ({elapsed:.2f}s)"
    return {res.task_id: res for res in results}


@pytest.mark.parametrize("task", UI_BENCHMARK_TASKS, ids=lambda t: t.task_id)
def test_reference_solution_passes_full_pipeline(
    task,
    all_12_reference_results: dict[str, UiVerificationResult],
) -> None:
    res = all_12_reference_results[task.task_id]
    assert res.typecheck_ok, f"Typecheck failed: {res.typecheck_errors}"
    assert res.build_ok, f"Vite build failed: {res.build_error}"
    assert res.runtime_clean, f"Runtime errors: {res.runtime_errors}"
    assert res.responsive_clean, f"Responsive overflow: {res.responsive_report}"
    assert res.wcag_contrast_clean, f"WCAG contrast failures: {res.wcag_failures}"
    assert res.a11y_clean, f"A11y issues: {res.a11y_issues}"
    assert res.anti_slop_clean, f"Anti-slop issues: {res.anti_slop_issues}"
    assert res.behavior_passed, f"Behavior failed: {res.behavior_report}"
    assert res.passed_all is True
    assert res.shaped_reward == 1.0


def test_single_shot_verify_ui_candidate_matches_batch() -> None:
    task = get_task_by_id("native_confirm_dialog")
    res = verify_ui_candidate(
        task_id=task.task_id,
        app_tsx=task.reference_tsx,
        styles_css=task.reference_css,
        behavior_checks=list(task.behavior_checks),
    )
    assert res.passed_all is True
    assert res.shaped_reward == 1.0


# ----------------------------------------------------------------------
# Negative Tests: Verify every failure mode is caught reliably
# ----------------------------------------------------------------------


def test_negative_catches_typescript_compile_error() -> None:
    bad_tsx = """\
export default function App() {
  const count: number = "not-a-number";
  return <main><h1>Broken {count}</h1></main>;
}
"""
    res = verify_ui_candidate(task_id="neg_ts_error", app_tsx=bad_tsx, styles_css="")
    assert res.typecheck_ok is False
    assert res.build_ok is False
    assert res.shaped_reward == 0.0
    assert res.failure_mode == "typecheck_error"
    assert any("TS2322" in err for err in res.typecheck_errors)


def test_negative_catches_mobile_horizontal_overflow() -> None:
    overflow_tsx = """\
export default function App() {
  return (
    <main>
      <h1>Wide Layout</h1>
      <div className="too-wide">This fixed-width container overflows 390px mobile viewports.</div>
    </main>
  );
}
"""
    overflow_css = """\
:root { color-scheme: light dark; }
body { margin: 0; background: #ffffff; color: #0f172a; }
.too-wide { width: 920px; padding: 16px; background: #f1f5f9; }
"""
    res = verify_ui_candidate(
        task_id="neg_overflow",
        app_tsx=overflow_tsx,
        styles_css=overflow_css,
    )
    assert res.typecheck_ok is True
    assert res.build_ok is True
    assert res.runtime_clean is True
    assert res.responsive_clean is False
    assert res.responsive_report["mobile"]["overflow"] is True
    assert res.shaped_reward < 1.0


def test_negative_catches_wcag_contrast_failure() -> None:
    low_contrast_tsx = """\
export default function App() {
  return (
    <main>
      <h1>Contrast Audit Target</h1>
      <p className="unreadable">Low contrast body text that violates WCAG 2.1 AA 4.5:1 ratio.</p>
    </main>
  );
}
"""
    low_contrast_css = """\
body { margin: 0; padding: 16px; background: #ffffff; color: #0f172a; }
.unreadable { color: #cbd5e1; background: #ffffff; font-size: 16px; }
"""
    res = verify_ui_candidate(
        task_id="neg_wcag_contrast",
        app_tsx=low_contrast_tsx,
        styles_css=low_contrast_css,
    )
    assert res.typecheck_ok is True
    assert res.build_ok is True
    assert res.runtime_clean is True
    assert res.wcag_contrast_clean is False
    assert len(res.wcag_failures) >= 1
    assert res.wcag_failures[0]["ratio"] < 4.5
    assert res.shaped_reward < 1.0


def test_negative_catches_uncaught_runtime_js_error() -> None:
    crash_tsx = """\
export default function App() {
  if (typeof window !== 'undefined') {
    throw new Error('Simulated uncaught runtime crash during mount');
  }
  return <main><h1>Never reached</h1></main>;
}
"""
    res = verify_ui_candidate(
        task_id="neg_runtime_crash",
        app_tsx=crash_tsx,
        styles_css="",
        behavior_checks=[{"action": "assertVisible", "selector": "h1"}],
    )
    assert res.typecheck_ok is True
    assert res.build_ok is True
    assert res.runtime_clean is False
    assert res.behavior_passed is False
    assert len(res.runtime_errors) >= 1
    assert res.shaped_reward < 0.70


def test_negative_catches_anti_slop_placeholder_and_decorative_stacking() -> None:
    slop_tsx = """\
export default function App() {
  return (
    <main className="slop-card">
      <h1 className="slop-heading">Next-Gen Dashboard</h1>
      <p>Lorem ipsum dolor sit amet, placeholder text for feature card.</p>
      <svg width="0" height="0" aria-hidden="true"></svg>
    </main>
  );
}
"""
    slop_css = """\
body { margin: 0; padding: 16px; background: #0f172a; color: #f8fafc; }
.slop-card {
  padding: 20px;
  background: rgba(30, 41, 59, 0.7);
  backdrop-filter: blur(18px);
  box-shadow: 0 0 36px rgba(168, 85, 247, 0.65);
  border-radius: 16px;
}
.slop-heading {
  background-image: linear-gradient(90deg, #a855f7, #38bdf8);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  -webkit-text-fill-color: transparent;
}
"""
    res = verify_ui_candidate(
        task_id="neg_anti_slop",
        app_tsx=slop_tsx,
        styles_css=slop_css,
    )
    assert res.typecheck_ok is True
    assert res.build_ok is True
    assert res.anti_slop_clean is False
    joined = " | ".join(res.anti_slop_issues).lower()
    assert "lorem" in joined or "placeholder" in joined
    assert "decorative stacking" in joined
    assert res.shaped_reward < 1.0


def test_negative_catches_a11y_redundant_dialog_and_positive_tabindex() -> None:
    bad_a11y_tsx = """\
export default function App() {
  return (
    <main>
      <h1>Bad Accessibility Example</h1>
      <input type="text" tabIndex={3} />
      <dialog role="dialog" aria-modal="true">
        <p>Redundant ARIA on native dialog</p>
      </dialog>
    </main>
  );
}
"""
    bad_a11y_css = """\
body { margin: 0; padding: 16px; background: #ffffff; color: #0f172a; }
input { min-height: 32px; border: 1px solid #334155; }
"""
    res = verify_ui_candidate(
        task_id="neg_a11y",
        app_tsx=bad_a11y_tsx,
        styles_css=bad_a11y_css,
    )
    assert res.typecheck_ok is True
    assert res.build_ok is True
    assert res.a11y_clean is False
    joined = " | ".join(res.a11y_issues)
    assert "Unlabeled form control" in joined
    assert 'Redundant role="dialog"' in joined
    assert "Redundant aria-modal" in joined
    assert 'Positive tabindex="3"' in joined
    assert res.shaped_reward < 1.0
