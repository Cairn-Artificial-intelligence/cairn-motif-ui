#!/usr/bin/env python3
"""Headless RTX 3050m (4 GB) local GGUF benchmark wrapper for `cairn-motif-ui`.

Launches `llama-server.exe` with dGPU-LUID-isolated Windows WDDM Shared GPU Memory
monitoring alongside headless Google Chrome (Playwright), runs `eval_ui.py` across the
12-task React+TS suite, and saves `<out-dir>/local_ui_gate.json`.

Important: Do NOT pass `--reasoning-format deepseek` for Gemma 4 — Gemma 4 uses its own
native thought parser in `llama.cpp b13559`.
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any

_DGPU_INSTANCE: str | None = None


def _detect_dgpu_instance() -> str | None:
    if os.name != "nt":
        return None
    ps_cmd = (
        "$ded = (Get-Counter '\\GPU Adapter Memory(*)\\Dedicated Usage' -ErrorAction SilentlyContinue).CounterSamples | "
        "Sort-Object CookedValue -Descending | Select-Object -First 1; "
        "if ($ded) { $ded.InstanceName }"
    )
    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
    except Exception:
        pass
    return None


def query_dgpu_memory_mib() -> dict[str, float]:
    global _DGPU_INSTANCE
    dedicated = 0.0
    shared = 0.0
    try:
        proc = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            dedicated = float(proc.stdout.strip().splitlines()[0].strip())
    except Exception:
        pass

    if os.name == "nt":
        if _DGPU_INSTANCE is None:
            _DGPU_INSTANCE = _detect_dgpu_instance()
        if _DGPU_INSTANCE:
            ps_cmd = (
                f"$s = (Get-Counter \"\\GPU Adapter Memory({_DGPU_INSTANCE})\\Shared Usage\" "
                "-ErrorAction SilentlyContinue).CounterSamples | Select-Object -First 1 -ExpandProperty CookedValue; "
                "if ($null -ne $s) { [math]::Round($s / 1MB, 1) } else { 0 }"
            )
            try:
                proc = subprocess.run(
                    ["powershell", "-NoProfile", "-Command", ps_cmd],
                    capture_output=True,
                    text=True,
                    timeout=6,
                    check=False,
                )
                if proc.returncode == 0 and proc.stdout.strip():
                    shared = float(proc.stdout.strip().replace(",", "."))
            except Exception:
                pass
    return {"dedicated_mib": round(dedicated, 1), "shared_mib": round(shared, 1)}


class PeakGpuMemoryMonitor:
    def __init__(self, interval_sec: float = 0.75) -> None:
        self._interval = interval_sec
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.baseline = {"dedicated_mib": 0.0, "shared_mib": 0.0}
        self.peak_dedicated_mib = 0.0
        self.peak_shared_mib = 0.0
        self.samples = 0

    def start(self) -> None:
        self.baseline = query_dgpu_memory_mib()
        if os.name == "nt":
            for _ in range(3):
                if self.baseline["shared_mib"] > 0.0:
                    break
                time.sleep(0.5)
                self.baseline = query_dgpu_memory_mib()
        self.peak_dedicated_mib = self.baseline["dedicated_mib"]
        self.peak_shared_mib = self.baseline["shared_mib"]
        self.samples = 1
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def _loop(self) -> None:
        while not self._stop.is_set():
            snap = query_dgpu_memory_mib()
            self.peak_dedicated_mib = max(self.peak_dedicated_mib, snap["dedicated_mib"])
            self.peak_shared_mib = max(self.peak_shared_mib, snap["shared_mib"])
            self.samples += 1
            self._stop.wait(self._interval)

    def stop(self) -> dict[str, Any]:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=5.0)
        snap = query_dgpu_memory_mib()
        self.peak_dedicated_mib = max(self.peak_dedicated_mib, snap["dedicated_mib"])
        self.peak_shared_mib = max(self.peak_shared_mib, snap["shared_mib"])
        ded_delta = round(self.peak_dedicated_mib - self.baseline["dedicated_mib"], 1)
        shr_delta = round(self.peak_shared_mib - self.baseline["shared_mib"], 1)
        return {
            "baseline_dedicated_mib": self.baseline["dedicated_mib"],
            "peak_dedicated_mib": round(self.peak_dedicated_mib, 1),
            "dedicated_delta_mib": ded_delta,
            "baseline_shared_mib": self.baseline["shared_mib"],
            "peak_shared_mib": round(self.peak_shared_mib, 1),
            "shared_delta_mib": shr_delta,
            "true_full_gpu": shr_delta < 128.0,
            "samples": self.samples,
        }


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def wait_server_ready(base_url: str, proc: subprocess.Popen[str], timeout_sec: int = 120) -> None:
    deadline = time.time() + timeout_sec
    health_url = base_url.rstrip("/") + "/health"
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"llama-server exited early with rc={proc.returncode}")
        try:
            with urllib.request.urlopen(health_url, timeout=3) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    if data.get("status") == "ok":
                        return
        except Exception:
            pass
        time.sleep(0.5)
    raise TimeoutError(f"llama-server did not become healthy within {timeout_sec}s")


def run_thinking_probe(base_url: str, alias: str, max_tokens: int = 1536) -> dict[str, Any]:
    endpoint = base_url.rstrip("/") + "/v1/chat/completions"
    payload = {
        "model": alias,
        "messages": [
            {
                "role": "user",
                "content": "Return a concise TypeScript function `clamp(v: number, lo: number, hi: number): number`.",
            }
        ],
        "max_tokens": max_tokens,
        "temperature": 0.0,
        "stream": False,
        "chat_template_kwargs": {"enable_thinking": True},
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer local-no-key"},
        method="POST",
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=180) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    dt = max(1e-6, time.perf_counter() - t0)
    choice = (body.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    timings = body.get("timings") or {}
    usage = body.get("usage") or {}
    content = str(msg.get("content") or "")
    reasoning = str(msg.get("reasoning_content") or "")
    return {
        "has_reasoning_content": bool(reasoning),
        "reasoning_chars": len(reasoning),
        "reasoning_head": reasoning[:160],
        "content_chars": len(content),
        "content_head": content[:160],
        "completion_tokens": int(usage.get("completion_tokens") or 0),
        "predicted_per_second": round(float(timings.get("predicted_per_second") or 0.0), 2),
        "wall_sec": round(dt, 2),
    }


def main() -> int:
    global _DGPU_INSTANCE
    p = argparse.ArgumentParser(description="Local RTX 3050m 4 GB GGUF Gate for Cairn Motif-UI")
    p.add_argument("--llama-server", required=True)
    p.add_argument("--gguf", required=True)
    p.add_argument("--alias", required=True)
    p.add_argument("--mode", choices=("non_thinking", "thinking"), default="non_thinking")
    p.add_argument("--reasoning-budget", type=int, default=1024)
    p.add_argument("--ctx", type=int, default=8192)
    p.add_argument("--kv-type", default="q8_0")
    p.add_argument("--max-new-tokens", type=int, default=4096)
    p.add_argument("--repair-turns", type=int, default=1, choices=(0, 1))
    p.add_argument("--probe-only", action="store_true")
    p.add_argument("--out-dir", required=True)
    args = p.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    _DGPU_INSTANCE = _detect_dgpu_instance()
    port = find_free_port()
    base_url = f"http://127.0.0.1:{port}"

    cmd = [
        args.llama_server,
        "-m",
        args.gguf,
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
        "-ngl",
        "99",
        "-fit",
        "off",
        "-c",
        str(args.ctx),
        "-np",
        "1",
        "-b",
        "128",
        "-ub",
        "64",
        "-fa",
        "on",
        "-ctk",
        args.kv_type,
        "-ctv",
        args.kv_type,
        "--jinja",
    ]
    if args.mode == "non_thinking":
        cmd.extend(["--reasoning", "off"])
    else:
        cmd.extend(["--reasoning", "on", "--reasoning-budget", str(args.reasoning_budget)])

    print(f"[init] dGPU WDDM instance={_DGPU_INSTANCE} | baseline={query_dgpu_memory_mib()}", flush=True)
    print("[server]", " ".join(cmd), flush=True)

    mon = PeakGpuMemoryMonitor(interval_sec=0.75)
    mon.start()
    srv_log = (out_dir / "llama_server.log").open("w", encoding="utf-8")
    proc = subprocess.Popen(cmd, stdout=srv_log, stderr=subprocess.STDOUT, text=True)
    report: dict[str, Any] = {
        "alias": args.alias,
        "gguf": str(args.gguf),
        "gguf_gib": round(Path(args.gguf).stat().st_size / (1024**3), 3),
        "mode": args.mode,
        "reasoning_budget": args.reasoning_budget if args.mode == "thinking" else 0,
        "ctx": args.ctx,
        "kv_type": args.kv_type,
        "dgpu_wddm_instance": _DGPU_INSTANCE,
    }
    try:
        wait_server_ready(base_url, proc, timeout_sec=120)
        time.sleep(1.5)
        report["vram_after_load"] = query_dgpu_memory_mib()
        print("[loaded] VRAM:", report["vram_after_load"], flush=True)

        if args.mode == "thinking":
            probe = run_thinking_probe(base_url, args.alias)
            report["thinking_probe"] = probe
            print("[thinking_probe]", json.dumps(probe, ensure_ascii=False), flush=True)
            if args.probe_only:
                out_json = out_dir / "local_ui_gate.json"
                out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
                return 0

        eval_script = Path(__file__).resolve().parent / "eval_ui.py"
        subprocess.run(
            [
                sys.executable,
                str(eval_script),
                "--openai-base-url",
                base_url + "/v1",
                "--models",
                args.alias,
                "--model-alias",
                args.alias,
                "--mode",
                args.mode,
                "--max-new-tokens",
                str(args.max_new_tokens),
                "--repair-turns",
                str(args.repair_turns),
                "--out-dir",
                str(out_dir),
            ],
            check=True,
        )
        report["ui_summary"] = json.loads((out_dir / "summary.json").read_text(encoding="utf-8"))
    finally:
        proc.terminate()
        try:
            proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate(timeout=5)
        srv_log.close()
        time.sleep(2.0)
        report["peak_vram_summary"] = mon.stop()

    out_json = out_dir / "local_ui_gate.json"
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[done] Peak VRAM:", json.dumps(report["peak_vram_summary"]), flush=True)
    print(f"[saved] {out_json}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
