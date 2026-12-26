#!/usr/bin/env python3
"""Cairn AI Motif-UI Benchmark Evaluation Runner (CAIRN-TR-2026-04).

Evaluates compact multimodal / UI models across the 12-task Cairn Motif-UI suite
using strict TypeScript, Vite production bundling, and headless Chrome Playwright
across Desktop (1440x900) and Mobile (390x844).

Supported backends:
  1. Hugging Face Transformers (e.g., Qwen/Qwen3.5-4B, google/gemma-4-E2B-it, google/gemma-4-E4B-it)
  2. OpenAI-compatible local llama-server endpoint (--openai-base-url http://127.0.0.1:8080/v1)
  3. Reference baseline verification (--reference-baseline)

Outputs:
  - traces.jsonl (cairn.trace.v1 compatible)
  - summary.md
  - summary.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import gc
import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Any

os.environ.setdefault("USE_HUB_KERNELS", "NO")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

SCRIPT_DIR = Path(__file__).resolve().parent
SRC_DIR = SCRIPT_DIR.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from motif_ui.tasks import UiBenchmarkTask, select_ui_tasks  # noqa: E402
from motif_ui.verifier import (  # noqa: E402
    UiVerificationResult,
    extract_ui_code_blocks,
    verify_ui_candidate,
)

SUPPORTED_DEFAULT_MODELS = (
    "Qwen/Qwen3.5-4B",
    "google/gemma-4-E2B-it",
    "google/gemma-4-E4B-it",
)

SYSTEM_PROMPT = (
    "You are Motif-UI, an expert frontend engineer specializing in strict TypeScript React, "
    "modern semantic HTML/CSS, WCAG 2.1 AA accessibility, and responsive zero-overflow layouts. "
    "Output a complete ```tsx block for App.tsx and a complete ```css block for styles.css. "
    "Use only `react`, avoid placeholder/lorem copy, avoid decorative stacking, and never add "
    "redundant role=\"dialog\" or aria-modal attributes to native <dialog> elements."
)


def _utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _render_hf_messages(tokenizer: Any, messages: list[dict[str, str]], mode: str) -> str:
    if hasattr(tokenizer, "apply_chat_template") and getattr(tokenizer, "chat_template", None):
        try:
            return str(
                tokenizer.apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=True,
                    enable_thinking=(mode == "thinking"),
                )
            )
        except TypeError:
            return str(
                tokenizer.apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=True,
                )
            )
    parts = [f"{m['role'].upper()}:\n{m['content']}\n" for m in messages]
    parts.append("ASSISTANT:\n")
    return "\n".join(parts)


def load_hf_model_and_tokenizer(
    model_id: str,
    *,
    adapter_path: str | None = None,
    load_in_4bit: bool = False,
) -> tuple[Any, Any]:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    token = os.environ.get("HF_TOKEN") or None
    tok = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True, token=token)
    if tok.pad_token_id is None and tok.eos_token_id is not None:
        tok.pad_token_id = tok.eos_token_id

    native_bf16 = torch.cuda.is_available() and torch.cuda.is_bf16_supported(including_emulation=False)
    is_gemma4 = "gemma-4" in model_id.lower() or "gemma4" in model_id.lower()
    use_4bit = load_in_4bit or (is_gemma4 and torch.cuda.is_available() and not native_bf16)

    kwargs: dict[str, Any] = {
        "trust_remote_code": True,
        "device_map": "auto" if torch.cuda.is_available() else None,
        "token": token,
    }
    if use_4bit and torch.cuda.is_available():
        from transformers import BitsAndBytesConfig

        compute_dtype = torch.bfloat16 if native_bf16 else (torch.float32 if is_gemma4 else torch.float16)
        kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=compute_dtype,
        )
    elif torch.cuda.is_available():
        kwargs["dtype"] = torch.bfloat16 if native_bf16 else torch.float16

    try:
        model = AutoModelForCausalLM.from_pretrained(model_id, **kwargs)
    except TypeError:
        if "dtype" in kwargs:
            kwargs["torch_dtype"] = kwargs.pop("dtype")
        model = AutoModelForCausalLM.from_pretrained(model_id, **kwargs)

    if adapter_path:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter_path)
        if not use_4bit and hasattr(model, "merge_and_unload"):
            model = model.merge_and_unload()
    model.eval()
    return model, tok


def generate_hf(
    model: Any,
    tokenizer: Any,
    messages: list[dict[str, str]],
    *,
    mode: str,
    max_new_tokens: int,
    temperature: float,
    top_p: float,
) -> tuple[str, int, float]:
    import torch

    prompt = _render_hf_messages(tokenizer, messages, mode)
    dev = next(model.parameters()).device
    enc = tokenizer(prompt, return_tensors="pt", add_special_tokens=False)
    input_ids = enc["input_ids"].to(dev)
    attn_mask = enc.get("attention_mask")
    if attn_mask is not None:
        attn_mask = attn_mask.to(dev)

    gen_kwargs: dict[str, Any] = {
        "input_ids": input_ids,
        "max_new_tokens": max_new_tokens,
        "do_sample": temperature > 0.0,
        "pad_token_id": tokenizer.pad_token_id,
        "use_cache": True,
    }
    if attn_mask is not None:
        gen_kwargs["attention_mask"] = attn_mask
    if temperature > 0.0:
        gen_kwargs["temperature"] = temperature
        gen_kwargs["top_p"] = top_p

    t0 = time.perf_counter()
    with torch.no_grad():
        out = model.generate(**gen_kwargs)
    elapsed = max(1e-6, time.perf_counter() - t0)

    gen_ids = out[0][input_ids.shape[1] :]
    n_toks = int(gen_ids.shape[0])
    text = tokenizer.decode(gen_ids, skip_special_tokens=True)
    return text, n_toks, n_toks / elapsed


def generate_openai_compatible(
    base_url: str,
    model_name: str,
    messages: list[dict[str, str]],
    *,
    api_key: str,
    mode: str = "non_thinking",
    max_new_tokens: int,
    temperature: float,
    top_p: float,
    timeout_sec: int = 180,
) -> tuple[str, int, float, int]:
    """Query a local llama-server or OpenAI-compatible /v1/chat/completions endpoint."""
    endpoint = base_url.rstrip("/") + "/chat/completions"
    payload: dict[str, Any] = {
        "model": model_name,
        "messages": messages,
        "max_tokens": max_new_tokens,
        "temperature": temperature,
        "top_p": top_p,
        "stream": False,
        "chat_template_kwargs": {"enable_thinking": mode == "thinking"},
    }
    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    req = urllib.request.Request(endpoint, data=data, headers=headers, method="POST")
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"OpenAI endpoint HTTP {exc.code}: {detail[:400]}") from exc
    elapsed = max(1e-6, time.perf_counter() - t0)

    choice = (body.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    content = str(msg.get("content") or "")
    reasoning_chars = len(str(msg.get("reasoning_content") or ""))
    usage = body.get("usage") or {}
    n_toks = int(usage.get("completion_tokens") or max(1, len(content.split())))
    timings = body.get("timings") or {}
    tps = float(timings.get("predicted_per_second") or (n_toks / elapsed))
    return content, n_toks, tps, reasoning_chars


def _summarize_records(records: list[dict[str, Any]], model_label: str) -> dict[str, Any]:
    n = len(records)
    if n == 0:
        return {"model": model_label, "n": 0}

    def pct(pred: Any) -> float:
        return round(100.0 * sum(1 for r in records if pred(r)) / n, 2)

    by_category: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in records:
        by_category[r["category"]].append(r)

    cat_summary = {
        cat: {
            "n": len(items),
            "pass_all_pct": round(100.0 * sum(1 for x in items if x["passed_all"]) / len(items), 2),
            "mean_reward": round(sum(x["shaped_reward"] for x in items) / len(items), 4),
        }
        for cat, items in sorted(by_category.items())
    }

    return {
        "model": model_label,
        "n": n,
        "pass_all_pct": pct(lambda r: r["passed_all"]),
        "pass_with_repair_pct": pct(lambda r: r.get("passed_with_repair", r["passed_all"])),
        "typecheck_pct": pct(lambda r: r["verification"]["typecheck_ok"]),
        "build_pct": pct(lambda r: r["verification"]["build_ok"]),
        "runtime_clean_pct": pct(lambda r: r["verification"]["runtime_clean"]),
        "responsive_clean_pct": pct(lambda r: r["verification"]["responsive_clean"]),
        "wcag_contrast_clean_pct": pct(lambda r: r["verification"]["wcag_contrast_clean"]),
        "a11y_clean_pct": pct(lambda r: r["verification"]["a11y_clean"]),
        "anti_slop_clean_pct": pct(lambda r: r["verification"]["anti_slop_clean"]),
        "behavior_passed_pct": pct(lambda r: r["verification"]["behavior_passed"]),
        "mean_reward": round(sum(r["shaped_reward"] for r in records) / n, 4),
        "mean_tokens": round(sum(r["tokens"] for r in records) / n, 1),
        "mean_tok_per_s": round(sum(r["tok_per_s"] for r in records) / n, 2),
        "mean_reasoning_chars": round(sum(int(r.get("reasoning_chars") or 0) for r in records) / n, 1),
        "mean_verify_ms": round(
            sum(r["verification"].get("timings_ms", {}).get("total", 0) for r in records) / n, 1
        ),
        "by_category": cat_summary,
    }


def _render_summary_markdown(summaries: list[dict[str, Any]], run_id: str) -> str:
    lines = [
        f"# Cairn Motif-UI Evaluation Summary (`{run_id}`)",
        "",
        "| Model | N | Pass@1 | Pass+R1 | TSC | Build | Runtime | Resp | WCAG AA | A11y | Anti-Slop | Behavior | Mean Reward | Verify ms |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in summaries:
        lines.append(
            f"| `{s['model']}` | {s['n']} | **{s['pass_all_pct']:.1f}%** | {s['pass_with_repair_pct']:.1f}% "
            f"| {s['typecheck_pct']:.1f}% | {s['build_pct']:.1f}% | {s['runtime_clean_pct']:.1f}% "
            f"| {s['responsive_clean_pct']:.1f}% | {s['wcag_contrast_clean_pct']:.1f}% | {s['a11y_clean_pct']:.1f}% "
            f"| {s['anti_slop_clean_pct']:.1f}% | {s['behavior_passed_pct']:.1f}% "
            f"| **{s['mean_reward']:.4f}** | {s['mean_verify_ms']:.0f} |"
        )
    lines.append("")
    return "\n".join(lines)


def evaluate_tasks_for_model(
    *,
    model_id: str,
    model_alias: str | None,
    backend: str,
    tasks: list[UiBenchmarkTask],
    run_id: str,
    openai_base_url: str | None,
    api_key: str,
    adapter_path: str | None,
    load_in_4bit: bool,
    mode: str,
    max_new_tokens: int,
    temperature: float,
    top_p: float,
    repair_turns: int,
    chrome_path: str | None,
    timeout_ms: int,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    alias = model_alias or model_id.split("/")[-1]
    hf_model = None
    hf_tok = None
    if backend == "hf":
        hf_model, hf_tok = load_hf_model_and_tokenizer(
            model_id, adapter_path=adapter_path, load_in_4bit=load_in_4bit
        )

    records: list[dict[str, Any]] = []
    try:
        for idx, task in enumerate(tasks, 1):
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": task.format_user_prompt()},
            ]

            reasoning_chars = 0
            if backend == "reference":
                raw = f"```tsx\n{task.reference_tsx}\n```\n\n```css\n{task.reference_css}\n```"
                n_toks = len(raw.split())
                tps = 0.0
            elif backend == "openai":
                assert openai_base_url is not None
                raw, n_toks, tps, reasoning_chars = generate_openai_compatible(
                    openai_base_url,
                    model_id,
                    messages,
                    api_key=api_key,
                    mode=mode,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature,
                    top_p=top_p,
                )
            else:
                raw, n_toks, tps = generate_hf(
                    hf_model,
                    hf_tok,
                    messages,
                    mode=mode,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature,
                    top_p=top_p,
                )

            app_tsx, styles_css = extract_ui_code_blocks(raw)
            ver: UiVerificationResult = verify_ui_candidate(
                task_id=task.task_id,
                app_tsx=app_tsx,
                styles_css=styles_css,
                behavior_checks=list(task.behavior_checks),
                chrome_path=chrome_path,
                timeout_ms=timeout_ms,
            )

            passed_with_repair = ver.passed_all
            repair_ver: UiVerificationResult | None = None
            if repair_turns > 0 and not ver.passed_all and backend != "reference":
                repair_messages = messages + [
                    {"role": "assistant", "content": raw},
                    {
                        "role": "user",
                        "content": (
                            "Your UI candidate failed automated TypeScript/Vite/Chrome verification:\n"
                            f"```\n{ver.format_feedback()}\n```\n"
                            "Fix every reported issue and return complete ```tsx and ```css code blocks."
                        ),
                    },
                ]
                if backend == "openai":
                    assert openai_base_url is not None
                    raw2, _, _, _ = generate_openai_compatible(
                        openai_base_url,
                        model_id,
                        repair_messages,
                        api_key=api_key,
                        mode=mode,
                        max_new_tokens=max_new_tokens,
                        temperature=temperature,
                        top_p=top_p,
                    )
                else:
                    raw2, _, _ = generate_hf(
                        hf_model,
                        hf_tok,
                        repair_messages,
                        mode=mode,
                        max_new_tokens=max_new_tokens,
                        temperature=temperature,
                        top_p=top_p,
                    )
                tsx2, css2 = extract_ui_code_blocks(raw2)
                repair_ver = verify_ui_candidate(
                    task_id=task.task_id,
                    app_tsx=tsx2,
                    styles_css=css2,
                    behavior_checks=list(task.behavior_checks),
                    chrome_path=chrome_path,
                    timeout_ms=timeout_ms,
                )
                passed_with_repair = repair_ver.passed_all

            trace_row: dict[str, Any] = {
                "schema": "cairn.trace.v1",
                "run_id": run_id,
                "timestamp_utc": _utc_now_iso(),
                "model": alias,
                "model_id": model_id,
                "backend": backend,
                "task_id": task.task_id,
                "category": task.category,
                "passed_all": ver.passed_all,
                "passed_with_repair": passed_with_repair,
                "shaped_reward": ver.shaped_reward,
                "failure_mode": ver.failure_mode,
                "tokens": n_toks,
                "tok_per_s": round(tps, 2),
                "reasoning_chars": reasoning_chars,
                "verification": ver.to_dict(),
                "repair_verification": repair_ver.to_dict() if repair_ver is not None else None,
                "raw_response": raw,
            }
            records.append(trace_row)
            status_tag = "PASS" if ver.passed_all else ("PASS+R1" if passed_with_repair else ver.failure_mode)
            ms = ver.timings_ms.get("total", 0)
            print(
                f"  [{idx:02d}/{len(tasks):02d}] {task.task_id:<30s} | {status_tag:<20s} "
                f"| reward={ver.shaped_reward:.2f} | verify={ms:4d}ms",
                flush=True,
            )
    finally:
        if hf_model is not None:
            del hf_model
            gc.collect()

    summary = _summarize_records(records, alias)
    return summary, records


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate UI models on Cairn Motif-UI (12 tasks).")
    parser.add_argument(
        "--models",
        nargs="+",
        default=list(SUPPORTED_DEFAULT_MODELS),
        help="Model IDs for Hugging Face or OpenAI-compatible llama-server.",
    )
    parser.add_argument("--model-alias", default=None, help="Optional display alias when evaluating 1 model.")
    parser.add_argument(
        "--openai-base-url",
        default=None,
        help="Evaluate via OpenAI-compatible endpoint (e.g. http://127.0.0.1:8080/v1 for llama-server).",
    )
    parser.add_argument("--api-key", default=os.environ.get("OPENAI_API_KEY", "local-no-key"))
    parser.add_argument(
        "--reference-baseline",
        action="store_true",
        help="Verify built-in reference solutions end-to-end without model inference.",
    )
    parser.add_argument("--adapter-path", default=None, help="Optional PEFT LoRA adapter path for HF models.")
    parser.add_argument("--load-in-4bit", action="store_true", help="Load HF model in 4-bit NF4.")
    parser.add_argument("--mode", choices=("non_thinking", "thinking"), default="non_thinking")
    parser.add_argument("--category", default=None, help="Filter tasks to a single category.")
    parser.add_argument("--task-ids", nargs="+", default=None, help="Filter tasks to specific task IDs.")
    parser.add_argument("--limit", type=int, default=None, help="Maximum number of tasks to run.")
    parser.add_argument("--max-new-tokens", type=int, default=2048)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--top-p", type=float, default=1.0)
    parser.add_argument("--repair-turns", type=int, default=0, choices=(0, 1))
    parser.add_argument("--chrome-path", default=None)
    parser.add_argument("--timeout-ms", type=int, default=15000)
    parser.add_argument("--out-dir", default="runs/eval_ui", help="Directory for traces.jsonl and summary.md.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    tasks = select_ui_tasks(category=args.category, task_ids=args.task_ids, limit=args.limit)
    if not tasks:
        print("No Motif-UI tasks matched the selection filters.", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    run_id = f"motif-ui-{dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"

    if args.reference_baseline:
        backend = "reference"
        model_list = ["reference-baseline"]
    elif args.openai_base_url:
        backend = "openai"
        model_list = args.models
    else:
        backend = "hf"
        model_list = args.models

    all_traces: list[dict[str, Any]] = []
    summaries: list[dict[str, Any]] = []

    for model_id in model_list:
        print(f"\n=== Motif-UI Eval: {model_id} (backend={backend}, tasks={len(tasks)}) ===", flush=True)
        summary, traces = evaluate_tasks_for_model(
            model_id=model_id,
            model_alias=args.model_alias if len(model_list) == 1 else None,
            backend=backend,
            tasks=tasks,
            run_id=run_id,
            openai_base_url=args.openai_base_url,
            api_key=args.api_key,
            adapter_path=args.adapter_path,
            load_in_4bit=args.load_in_4bit,
            mode=args.mode,
            max_new_tokens=args.max_new_tokens,
            temperature=args.temperature,
            top_p=args.top_p,
            repair_turns=args.repair_turns,
            chrome_path=args.chrome_path,
            timeout_ms=args.timeout_ms,
        )
        summaries.append(summary)
        all_traces.extend(traces)

    traces_path = out_dir / "traces.jsonl"
    with traces_path.open("w", encoding="utf-8") as fh:
        for row in all_traces:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    summary_md = _render_summary_markdown(summaries, run_id)
    (out_dir / "summary.md").write_text(summary_md, encoding="utf-8")
    (out_dir / "summary.json").write_text(
        json.dumps({"run_id": run_id, "backend": backend, "summaries": summaries}, indent=2),
        encoding="utf-8",
    )

    print("\n" + summary_md, flush=True)
    print(f"Wrote {traces_path} ({len(all_traces)} traces) and {out_dir / 'summary.md'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
