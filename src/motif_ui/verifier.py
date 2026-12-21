"""Python interface to the Cairn Motif-UI TypeScript + Vite + Headless Chrome Playwright verifier."""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

DEFAULT_CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
REPO_ROOT = Path(__file__).resolve().parents[2]
HARNESS_DIR = REPO_ROOT / "harness"
VERIFY_SCRIPT = HARNESS_DIR / "verify_ui.mjs"


@dataclass
class UiVerificationResult:
    """Structured result from the TypeScript + Vite + Headless Chrome verifier."""

    task_id: str
    typecheck_ok: bool
    build_ok: bool
    runtime_clean: bool
    responsive_clean: bool
    wcag_contrast_clean: bool
    a11y_clean: bool
    anti_slop_clean: bool
    behavior_passed: bool
    shaped_reward: float
    failure_mode: str = "pass"
    typecheck_errors: list[str] = field(default_factory=list)
    build_error: str = ""
    runtime_errors: list[str] = field(default_factory=list)
    responsive_report: dict[str, Any] = field(default_factory=dict)
    wcag_failures: list[dict[str, Any]] = field(default_factory=list)
    a11y_issues: list[str] = field(default_factory=list)
    anti_slop_issues: list[str] = field(default_factory=list)
    behavior_report: dict[str, Any] = field(default_factory=dict)
    timings_ms: dict[str, int] = field(default_factory=dict)

    @property
    def passed_all(self) -> bool:
        return (
            self.typecheck_ok
            and self.build_ok
            and self.runtime_clean
            and self.responsive_clean
            and self.wcag_contrast_clean
            and self.a11y_clean
            and self.anti_slop_clean
            and self.behavior_passed
        )

    def format_feedback(self, max_chars: int = 1600) -> str:
        """Concise diagnostic feedback suitable for 1-turn self-repair or RLVR logging."""
        lines: list[str] = [f"failure_mode: {self.failure_mode} (reward={self.shaped_reward:.2f})"]
        if self.typecheck_errors:
            lines.append("TypeScript errors:")
            lines.extend(f"  - {e}" for e in self.typecheck_errors[:6])
        if self.build_error:
            lines.append(f"Vite build error: {self.build_error[:400]}")
        if self.runtime_errors:
            lines.append("Runtime errors:")
            lines.extend(f"  - {e}" for e in self.runtime_errors[:6])
        if not self.responsive_clean and self.responsive_report:
            lines.append(f"Responsive overflow: {json.dumps(self.responsive_report)}")
        if self.wcag_failures:
            lines.append("WCAG contrast failures:")
            for f in self.wcag_failures[:5]:
                lines.append(
                    f"  - [{f.get('viewport')}] {f.get('selector')} \"{f.get('text')}\" "
                    f"ratio={f.get('ratio')} < {f.get('required')} (fg={f.get('fg')}, bg={f.get('bg')})"
                )
        if self.a11y_issues:
            lines.append("Accessibility issues:")
            lines.extend(f"  - {i}" for i in self.a11y_issues[:6])
        if self.anti_slop_issues:
            lines.append("Anti-slop defects:")
            lines.extend(f"  - {i}" for i in self.anti_slop_issues[:6])
        if not self.behavior_passed and self.behavior_report.get("error"):
            lines.append(
                f"Behavior check failed at step {self.behavior_report.get('failed_step', '')}: "
                f"{self.behavior_report.get('error')}"
            )
        return "\n".join(lines)[:max_chars]

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "typecheck_ok": self.typecheck_ok,
            "build_ok": self.build_ok,
            "runtime_clean": self.runtime_clean,
            "responsive_clean": self.responsive_clean,
            "wcag_contrast_clean": self.wcag_contrast_clean,
            "a11y_clean": self.a11y_clean,
            "anti_slop_clean": self.anti_slop_clean,
            "behavior_passed": self.behavior_passed,
            "passed_all": self.passed_all,
            "shaped_reward": self.shaped_reward,
            "failure_mode": self.failure_mode,
            "typecheck_errors": self.typecheck_errors,
            "build_error": self.build_error,
            "runtime_errors": self.runtime_errors,
            "responsive_report": self.responsive_report,
            "wcag_failures": self.wcag_failures,
            "a11y_issues": self.a11y_issues,
            "anti_slop_issues": self.anti_slop_issues,
            "behavior_report": self.behavior_report,
            "timings_ms": self.timings_ms,
        }


def compute_shaped_ui_reward(
    *,
    typecheck_ok: bool,
    build_ok: bool,
    runtime_clean: bool,
    responsive_clean: bool,
    wcag_contrast_clean: bool,
    a11y_clean: bool,
    anti_slop_clean: bool,
    behavior_passed: bool,
) -> float:
    """Compute dense shaped RLVR reward in [0.0, 1.0].

    Weights:
      - 0.00 if typecheck or build fails
      - +0.20 typecheck_ok && build_ok
      - +0.15 runtime_clean
      - +0.15 responsive_clean
      - +0.15 wcag_contrast_clean
      - +0.10 a11y_clean
      - +0.10 anti_slop_clean
      - +0.15 behavior_passed (only awarded when build + runtime pass)
      Total = 1.00
    """
    if not (typecheck_ok and build_ok):
        return 0.0
    reward = 0.20
    if runtime_clean:
        reward += 0.15
    if responsive_clean:
        reward += 0.15
    if wcag_contrast_clean:
        reward += 0.15
    if a11y_clean:
        reward += 0.10
    if anti_slop_clean:
        reward += 0.10
    if runtime_clean and behavior_passed:
        reward += 0.15
    return round(reward, 4)


_FENCE_RE = re.compile(r"```([a-zA-Z0-9_.\-]*)\s*\r?\n(.*?)```", re.DOTALL)


def extract_ui_code_blocks(raw_response: str) -> tuple[str, str]:
    """Extract (app_tsx, styles_css) from fenced markdown blocks in an LLM completion.

    Supports ```tsx / ```typescriptreact / ```ts / ```jsx blocks for App.tsx
    and ```css blocks for styles.css. If multiple TSX blocks exist, prefers the
    one containing `export default`; if no fenced TSX block exists, treats raw
    code containing `export default` as App.tsx directly.
    """
    if not raw_response:
        return "", ""

    # Strip thinking tags if present (e.g. Qwen3.5 <think>...</think>)
    cleaned = re.sub(r"<think>.*?</think>", "", raw_response, flags=re.DOTALL | re.IGNORECASE).strip()

    tsx_candidates: list[str] = []
    css_candidates: list[str] = []

    for match in _FENCE_RE.finditer(cleaned):
        lang = (match.group(1) or "").strip().lower()
        body = match.group(2).strip()
        if not body:
            continue
        if lang in {"tsx", "typescriptreact", "ts", "typescript", "jsx", "javascriptreact", "react"}:
            tsx_candidates.append(body)
        elif lang == "css":
            css_candidates.append(body)
        elif lang == "":
            if "export default" in body or "return (" in body:
                tsx_candidates.append(body)
            elif "{" in body and ":" in body and ";" in body and "function " not in body:
                css_candidates.append(body)

    app_tsx = ""
    if tsx_candidates:
        for cand in tsx_candidates:
            if "export default" in cand:
                app_tsx = cand
                break
        if not app_tsx:
            app_tsx = max(tsx_candidates, key=len)
    elif "export default" in cleaned:
        app_tsx = cleaned

    styles_css = "\n\n".join(css_candidates)
    return app_tsx, styles_css


def _result_from_payload(data: dict[str, Any]) -> UiVerificationResult:
    shaped = compute_shaped_ui_reward(
        typecheck_ok=bool(data.get("typecheck_ok", False)),
        build_ok=bool(data.get("build_ok", False)),
        runtime_clean=bool(data.get("runtime_clean", False)),
        responsive_clean=bool(data.get("responsive_clean", False)),
        wcag_contrast_clean=bool(data.get("wcag_contrast_clean", False)),
        a11y_clean=bool(data.get("a11y_clean", False)),
        anti_slop_clean=bool(data.get("anti_slop_clean", False)),
        behavior_passed=bool(data.get("behavior_passed", False)),
    )
    return UiVerificationResult(
        task_id=str(data.get("task_id", "unnamed_task")),
        typecheck_ok=bool(data.get("typecheck_ok", False)),
        build_ok=bool(data.get("build_ok", False)),
        runtime_clean=bool(data.get("runtime_clean", False)),
        responsive_clean=bool(data.get("responsive_clean", False)),
        wcag_contrast_clean=bool(data.get("wcag_contrast_clean", False)),
        a11y_clean=bool(data.get("a11y_clean", False)),
        anti_slop_clean=bool(data.get("anti_slop_clean", False)),
        behavior_passed=bool(data.get("behavior_passed", False)),
        shaped_reward=shaped,
        failure_mode=str(data.get("failure_mode", "unknown")),
        typecheck_errors=list(data.get("typecheck_errors", [])),
        build_error=str(data.get("build_error", "")),
        runtime_errors=list(data.get("runtime_errors", [])),
        responsive_report=dict(data.get("responsive_report", {})),
        wcag_failures=list(data.get("wcag_failures", [])),
        a11y_issues=list(data.get("a11y_issues", [])),
        anti_slop_issues=list(data.get("anti_slop_issues", [])),
        behavior_report=dict(data.get("behavior_report", {})),
        timings_ms=dict(data.get("timings_ms", {})),
    )


def verify_ui_candidate(
    *,
    task_id: str,
    app_tsx: str,
    styles_css: str = "",
    behavior_checks: list[dict[str, Any]] | None = None,
    chrome_path: str | None = None,
    timeout_ms: int = 15000,
    node_bin: str = "node",
) -> UiVerificationResult:
    """Verify a single React+TypeScript UI candidate through tsc + vite build + headless Chrome."""
    if not app_tsx or not app_tsx.strip():
        return UiVerificationResult(
            task_id=task_id,
            typecheck_ok=False,
            build_ok=False,
            runtime_clean=False,
            responsive_clean=False,
            wcag_contrast_clean=False,
            a11y_clean=False,
            anti_slop_clean=False,
            behavior_passed=False,
            shaped_reward=0.0,
            failure_mode="empty_code",
            typecheck_errors=["No React/TypeScript App.tsx code extracted."],
        )

    payload = {
        "task_id": task_id,
        "app_tsx": app_tsx,
        "styles_css": styles_css,
        "behavior_checks": behavior_checks or [],
        "chrome_path": chrome_path or os.environ.get("MOTIF_UI_CHROME_PATH", DEFAULT_CHROME_PATH),
        "timeout_ms": timeout_ms,
    }

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".json",
        encoding="utf-8",
        delete=False,
    ) as tmp:
        json.dump(payload, tmp)
        tmp_path = Path(tmp.name)

    try:
        proc = subprocess.run(
            [node_bin, str(VERIFY_SCRIPT), "--input", str(tmp_path)],
            cwd=str(HARNESS_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=max(30, int(timeout_ms / 1000) + 30),
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"verify_ui.mjs failed (rc={proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}"
            )
        parsed = json.loads(proc.stdout)
        return _result_from_payload(parsed)
    finally:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass


def verify_ui_batch(
    items: list[dict[str, Any]],
    *,
    chrome_path: str | None = None,
    timeout_ms: int = 15000,
    node_bin: str = "node",
) -> list[UiVerificationResult]:
    """Verify multiple UI candidates in a single Node + Chromium process (reuses Chrome & TS libs)."""
    if not items:
        return []

    payload = {
        "chrome_path": chrome_path or os.environ.get("MOTIF_UI_CHROME_PATH", DEFAULT_CHROME_PATH),
        "timeout_ms": timeout_ms,
        "items": items,
    }

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".json",
        encoding="utf-8",
        delete=False,
    ) as tmp:
        json.dump(payload, tmp)
        tmp_path = Path(tmp.name)

    try:
        proc = subprocess.run(
            [node_bin, str(VERIFY_SCRIPT), "--batch", str(tmp_path)],
            cwd=str(HARNESS_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=max(60, len(items) * 20),
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"verify_ui.mjs --batch failed (rc={proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}"
            )
        parsed = json.loads(proc.stdout)
        return [_result_from_payload(entry) for entry in parsed]
    finally:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
