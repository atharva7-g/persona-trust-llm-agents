"""Minimal chat client for local Ollama, NVIDIA, vLLM and Anthropic endpoints, with per-call usage logging."""
import fcntl
import json
import os
import threading
import time

import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
NVIDIA_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
USAGE_LOG = os.path.join(os.path.dirname(__file__), "..", "logs", "usage.jsonl")
ENV_FILE = os.path.join(os.path.dirname(__file__), "..", ".env")

# API keys live in .env (git-ignored); existing environment variables take precedence.
if os.path.exists(ENV_FILE):
    for _line in open(ENV_FILE):
        _k, _sep, _v = _line.strip().partition("=")
        if _sep and not _k.startswith("#"):
            os.environ.setdefault(_k.strip(), _v.strip().strip("'\""))

# Anthropic is paid: USD per million tokens (input, output), and a hard cap on total spend over
# all Anthropic calls ever logged in usage.jsonl. A call that would start above the cap raises.
PRICES = {"claude-haiku-4-5-20251001": (1.0, 5.0)}
CLAUDE_BUDGET_USD = float(os.environ.get("CLAUDE_BUDGET_USD", "5"))
CLAUDE_BUDGET_MARGIN = 0.10  # calls in flight when the cap is reached still finish


class BudgetExceeded(RuntimeError):
    pass

_lock = threading.Lock()

# NIM free tier: the per-model limit is lower than the documented 40 requests/min once many
# requests are in flight. 24 workers at 36/min were blocked after 5 min (2026-10-20), and a block
# can last hours. So the rate adapts: halve on every 429, add a little after every success,
# never above NIM_RPM. Request starts are spaced evenly at the current rate.
NIM_RPM = float(os.environ.get("NIM_RPM", "20"))
_rate_lock = threading.Lock()
_next_slot = [0.0]
_rate = [NIM_RPM]


def _wait_for_slot():
    with _rate_lock:
        now = time.time()
        slot = max(now, _next_slot[0])
        _next_slot[0] = slot + 60.0 / _rate[0]
    time.sleep(max(0.0, slot - time.time()))


def _rate_feedback(ok):
    with _rate_lock:
        _rate[0] = min(NIM_RPM, _rate[0] + 0.3) if ok else max(1.0, _rate[0] / 2)


def _anthropic_spent():
    return sum(r.get("cost_usd", 0.0) for r in _usage_records() if r.get("backend") == "anthropic")


_spent = [None]


def _log_usage(record):
    with _lock:
        with open(USAGE_LOG, "a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)  # other processes append to the same file
            f.write(json.dumps(record) + "\n")
            if _spent[0] is not None:
                _spent[0] += record.get("cost_usd", 0.0)


def chat(messages, model="qwen2.5:7b", backend="ollama", temperature=1.0,
         max_tokens=600, seed=None, tag="", reasoning_effort=None):
    """Return (text, usage). Retries transient HTTP errors and rate limits."""
    attempt = 0
    while True:
        attempt += 1
        try:
            t0 = time.time()
            if backend == "ollama":
                opts = {"temperature": temperature, "num_predict": max_tokens}
                if seed is not None:
                    opts["seed"] = seed
                r = requests.post(f"{OLLAMA_URL}/api/chat", timeout=300, json={
                    "model": model, "stream": False, "messages": messages, "options": opts})
                r.raise_for_status()
                d = r.json()
                text = d["message"]["content"]
                usage = {"prompt_tokens": d.get("prompt_eval_count", 0),
                         "completion_tokens": d.get("eval_count", 0)}
            elif backend == "nvidia":
                _wait_for_slot()
                r = requests.post(NVIDIA_URL, timeout=300, headers={
                    "Authorization": f"Bearer {os.environ['NVIDIA_API_KEY']}"}, json={
                    "model": model, "messages": messages, "temperature": temperature,
                    "max_tokens": max_tokens,
                    **({"reasoning_effort": reasoning_effort} if reasoning_effort else {})})
                if r.status_code == 429:  # rate-limited: back off, never give up
                    _rate_feedback(False)
                    time.sleep(60)
                    attempt -= 1
                    continue
                r.raise_for_status()
                _rate_feedback(True)
                d = r.json()
                text = d["choices"][0]["message"]["content"] or ""
                usage = {k: d["usage"].get(k, 0) for k in ("prompt_tokens", "completion_tokens")}
            elif backend == "vllm":  # OpenAI-compatible server, e.g. vLLM on a Colab GPU
                r = requests.post(os.environ.get("VLLM_URL", "http://localhost:8000") + "/v1/chat/completions",
                                  timeout=600, json={"model": model, "messages": messages,
                                                     "temperature": temperature, "max_tokens": max_tokens,
                                                     **({"seed": seed} if seed is not None else {}),
                                                     # Qwen3-family models: answer directly, no thinking block
                                                     **({"chat_template_kwargs": {"enable_thinking": False}}
                                                        if os.environ.get("VLLM_NO_THINK") == "1" else {}),
                                                     # thinking models that cannot switch thinking off (Sarvam-30B):
                                                     # cap the reasoning; needs the server's --reasoning-parser
                                                     **({"thinking_token_budget": int(os.environ["VLLM_THINK_BUDGET"])}
                                                        if os.environ.get("VLLM_THINK_BUDGET") else {})})
                r.raise_for_status()
                d = r.json()
                text = d["choices"][0]["message"]["content"] or ""
                usage = {k: d["usage"].get(k, 0) for k in ("prompt_tokens", "completion_tokens")}
            elif backend == "anthropic":
                if model not in PRICES:
                    raise ValueError(f"no price for {model}; add it to PRICES so the cap works")
                with _lock:
                    if _spent[0] is None:
                        _spent[0] = _anthropic_spent()
                    if _spent[0] >= CLAUDE_BUDGET_USD - CLAUDE_BUDGET_MARGIN:
                        raise BudgetExceeded(f"Anthropic spend ${_spent[0]:.2f} reached cap ${CLAUDE_BUDGET_USD:.2f}")
                system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
                r = requests.post(ANTHROPIC_URL, timeout=300, headers={
                    "x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"},
                    json={"model": model, "max_tokens": max_tokens, "temperature": min(1.0, temperature),
                          "messages": [m for m in messages if m["role"] != "system"],
                          **({"system": system} if system else {})})
                if r.status_code in (429, 529):  # rate-limited or overloaded: back off, never give up
                    time.sleep(20)
                    attempt -= 1
                    continue
                if 400 <= r.status_code < 500:  # bad request or key: retrying will not help
                    raise RuntimeError(f"Anthropic {r.status_code}: {r.text[:300]}")
                r.raise_for_status()
                d = r.json()
                text = "".join(b.get("text", "") for b in d["content"] if b.get("type") == "text")
                usage = {"prompt_tokens": d["usage"]["input_tokens"],
                         "completion_tokens": d["usage"]["output_tokens"]}
            else:
                raise ValueError(backend)
            pin, pout = PRICES.get(model, (0.0, 0.0))
            cost = (usage["prompt_tokens"] * pin + usage["completion_tokens"] * pout) / 1e6
            _log_usage({"ts": time.time(), "backend": backend, "model": model, "tag": tag,
                        "secs": round(time.time() - t0, 2), "cost_usd": round(cost, 6), **usage})
            return text, usage
        except (requests.RequestException, KeyError) as e:
            if attempt >= 12:
                raise
            time.sleep(min(60, 3 * (attempt + 1)))


def _usage_lines():
    """Archived rows (logs/usage_archive_*.jsonl.gz: free-backend rows moved out to keep the file under GitHub's size
    limit; every Anthropic row stays in usage.jsonl), then the live log."""
    import glob
    import gzip
    for path in sorted(glob.glob(os.path.join(os.path.dirname(USAGE_LOG), "usage_archive_*.jsonl.gz"))):
        yield from gzip.open(path, "rt")
    if os.path.exists(USAGE_LOG):
        yield from open(USAGE_LOG)


def _usage_records():
    """Yield usage records. A line where two writes overlapped holds the head of one record
    followed by a whole record; the whole records in it are kept and the cut-off head is skipped."""
    for line in _usage_lines():
        line = line.strip()
        if not line:
            continue
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            for part in line.split('{"ts"')[1:]:
                try:
                    yield json.loads('{"ts"' + part)
                except json.JSONDecodeError:
                    pass


def usage_summary(tag_prefix=""):
    tot = {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0}
    for r in _usage_records():
        if r.get("tag", "").startswith(tag_prefix):
            tot["calls"] += 1
            for k in ("prompt_tokens", "completion_tokens", "cost_usd"):
                tot[k] += r.get(k, 0)
    return tot
