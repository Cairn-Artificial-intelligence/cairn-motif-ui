"""12 production-grade UI benchmark tasks for Cairn Motif-UI (`CAIRN-TR-2026-04`)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from motif_ui._tasks_part1 import TASKS_PART_1
from motif_ui._tasks_part2 import TASKS_PART_2


@dataclass(frozen=True)
class UiBenchmarkTask:
    """Single deterministic UI generation benchmark task with reference solution & Playwright checks."""

    task_id: str
    title: str
    category: str
    prompt: str
    behavior_checks: tuple[dict[str, Any], ...]
    reference_tsx: str
    reference_css: str

    def format_user_prompt(self) -> str:
        """Render the evaluation prompt instructing the model to emit App.tsx and styles.css."""
        return (
            f"Task: {self.title} ({self.category})\n\n"
            f"{self.prompt}\n\n"
            "Constraints:\n"
            "- Write strict TypeScript React (`export default function App()`), using only `react`.\n"
            "- Follow modern web standards: semantic landmarks (`<main>`, single `<h1>`), native `<dialog>` "
            "without redundant `role=\"dialog\"`/`aria-modal`, `color-scheme: light dark`, WCAG 2.1 AA contrast "
            "(>= 4.5:1 normal text, >= 3.0:1 large text), >= 24x24px interactive targets, zero horizontal "
            "overflow on desktop (1440px) and mobile (390px), and zero placeholder copy or decorative stacking.\n"
            "- Output two fenced code blocks: first a ```tsx block for `App.tsx`, then a ```css block for `styles.css`."
        )

    def to_verifier_item(self, app_tsx: str | None = None, styles_css: str | None = None) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "app_tsx": self.reference_tsx if app_tsx is None else app_tsx,
            "styles_css": self.reference_css if styles_css is None else styles_css,
            "behavior_checks": list(self.behavior_checks),
        }


UI_BENCHMARK_TASKS: tuple[UiBenchmarkTask, ...] = tuple(
    UiBenchmarkTask(
        task_id=raw["task_id"],
        title=raw["title"],
        category=raw["category"],
        prompt=raw["prompt"],
        behavior_checks=tuple(raw["behavior_checks"]),
        reference_tsx=raw["reference_tsx"],
        reference_css=raw["reference_css"],
    )
    for raw in (*TASKS_PART_1, *TASKS_PART_2)
)

_BY_ID: dict[str, UiBenchmarkTask] = {t.task_id: t for t in UI_BENCHMARK_TASKS}


def get_task_by_id(task_id: str) -> UiBenchmarkTask:
    if task_id not in _BY_ID:
        raise KeyError(f"Unknown Motif-UI task_id: {task_id!r}")
    return _BY_ID[task_id]


def select_ui_tasks(
    *,
    category: str | None = None,
    task_ids: list[str] | None = None,
    limit: int | None = None,
) -> list[UiBenchmarkTask]:
    tasks = list(UI_BENCHMARK_TASKS)
    if task_ids:
        wanted = set(task_ids)
        tasks = [t for t in tasks if t.task_id in wanted]
    if category:
        tasks = [t for t in tasks if t.category == category]
    if limit is not None:
        tasks = tasks[:limit]
    return tasks
