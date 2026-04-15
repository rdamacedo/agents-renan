#!/usr/bin/env python3
"""Performance benchmark for local LLM backends.

Usage:
    python bench.py                       # benchmark default model (mistral:7b)
    python bench.py --model phi4:14b      # benchmark a specific model
    python bench.py --num-ctx 4096        # override context window
    python bench.py --all                 # benchmark all models
    python bench.py --tools               # run tool-calling reliability test
    python bench.py --tools --all         # tool-calling test across all models
    python bench.py --endpoint http://localhost:8080  # test llama-server
    python bench.py --compare-ctx         # compare context window sizes

Measures:
    - Cold start (model load + first inference)
    - Warm inference (model already loaded)
    - Prompt evaluation speed (tokens/sec)
    - Token generation speed (tokens/sec)
    - Tool calling reliability (1, 5, 12, 28 tools)
"""

import argparse
import json
import time
import urllib.request
import sys

OLLAMA_URL = "http://localhost:11434"

# All models from main.py MODELS dict
ALL_MODELS = [
    "mistral:7b",
    "qwen2.5-coder:7b",
    "qwen3:8b",
    "llama3.2:latest",
    "phi4:14b",
    "codellama:13b",
    "deepseek-coder-v2",
    "gemma4",
]


def ollama_request(endpoint: str, payload: dict, timeout: int = 120) -> dict:
    """Send a request to Ollama API."""
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_URL}{endpoint}",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def unload_all_models():
    """Unload all loaded models to get clean cold-start measurements."""
    try:
        req = urllib.request.Request(f"{OLLAMA_URL}/api/ps")
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        for m in data.get("models", []):
            name = m["name"]
            ollama_request("/api/generate", {
                "model": name, "prompt": "", "keep_alive": 0
            })
            print(f"  Unloaded {name}")
    except Exception as e:
        print(f"  Warning: could not unload models: {e}")


def bench_single(model: str, num_ctx: int, prompt: str, label: str) -> dict:
    """Run a single benchmark and return timing data."""
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"num_ctx": num_ctx, "num_predict": 128},
    }

    start = time.perf_counter()
    result = ollama_request("/api/generate", payload)
    elapsed = time.perf_counter() - start

    eval_count = result.get("eval_count", 0)
    eval_duration_ns = result.get("eval_duration", 1)
    prompt_eval_count = result.get("prompt_eval_count", 0)
    prompt_eval_duration_ns = result.get("prompt_eval_duration", 1)
    total_duration_ns = result.get("total_duration", 0)

    gen_tps = eval_count / (eval_duration_ns / 1e9) if eval_duration_ns else 0
    prompt_tps = (
        prompt_eval_count / (prompt_eval_duration_ns / 1e9)
        if prompt_eval_duration_ns
        else 0
    )

    return {
        "label": label,
        "model": model,
        "num_ctx": num_ctx,
        "wall_time_s": round(elapsed, 2),
        "total_duration_s": round(total_duration_ns / 1e9, 2),
        "prompt_tokens": prompt_eval_count,
        "prompt_eval_tps": round(prompt_tps, 1),
        "gen_tokens": eval_count,
        "gen_tps": round(gen_tps, 1),
        "response_preview": result.get("response", "")[:80],
    }


def _make_tool_defs(n: int) -> list:
    """Generate N dummy tool definitions for testing tool calling."""
    base_tools = [
        {"type": "function", "function": {"name": "list_directory", "description": "List files and folders in a directory", "parameters": {"type": "object", "properties": {"path": {"type": "string", "description": "Directory path"}}, "required": ["path"]}}},
        {"type": "function", "function": {"name": "read_file", "description": "Read contents of a file", "parameters": {"type": "object", "properties": {"file_path": {"type": "string", "description": "Path to file"}}, "required": ["file_path"]}}},
        {"type": "function", "function": {"name": "write_file", "description": "Write content to a file", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}},
        {"type": "function", "function": {"name": "grep_search", "description": "Search for a pattern in files", "parameters": {"type": "object", "properties": {"pattern": {"type": "string"}, "path": {"type": "string"}}, "required": ["pattern"]}}},
        {"type": "function", "function": {"name": "run_shell_command", "description": "Execute a shell command", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}},
        {"type": "function", "function": {"name": "search_knowledge_base", "description": "Search the knowledge base for information", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
        {"type": "function", "function": {"name": "web_search", "description": "Search the web for information", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
        {"type": "function", "function": {"name": "fetch_url", "description": "Fetch content from a URL", "parameters": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}}},
        {"type": "function", "function": {"name": "git_status", "description": "Get the current git status", "parameters": {"type": "object", "properties": {}}}},
        {"type": "function", "function": {"name": "git_diff", "description": "Show git diff of changes", "parameters": {"type": "object", "properties": {}}}},
        {"type": "function", "function": {"name": "calculator", "description": "Evaluate a math expression", "parameters": {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]}}},
        {"type": "function", "function": {"name": "get_datetime", "description": "Get current date and time", "parameters": {"type": "object", "properties": {"timezone": {"type": "string"}}}}},
        {"type": "function", "function": {"name": "python_exec", "description": "Execute a Python code snippet", "parameters": {"type": "object", "properties": {"code": {"type": "string"}}, "required": ["code"]}}},
        {"type": "function", "function": {"name": "edit_file", "description": "Edit a file by replacing text", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "old_text": {"type": "string"}, "new_text": {"type": "string"}}, "required": ["file_path", "old_text", "new_text"]}}},
        {"type": "function", "function": {"name": "glob_search", "description": "Find files matching a glob pattern", "parameters": {"type": "object", "properties": {"pattern": {"type": "string"}}, "required": ["pattern"]}}},
        {"type": "function", "function": {"name": "analyze_code_structure", "description": "Analyze the structure of a codebase directory", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
        {"type": "function", "function": {"name": "explore_codebase", "description": "Explore and summarize a codebase", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
        {"type": "function", "function": {"name": "git_log", "description": "Show git commit log", "parameters": {"type": "object", "properties": {"n": {"type": "integer"}}}}},
        {"type": "function", "function": {"name": "git_commit", "description": "Create a git commit", "parameters": {"type": "object", "properties": {"message": {"type": "string"}, "files": {"type": "array", "items": {"type": "string"}}}, "required": ["message"]}}},
        {"type": "function", "function": {"name": "draft_professional_message", "description": "Draft a professional message or email", "parameters": {"type": "object", "properties": {"recipient": {"type": "string"}, "subject": {"type": "string"}, "body": {"type": "string"}}, "required": ["recipient", "subject"]}}},
        {"type": "function", "function": {"name": "ingest_to_kb", "description": "Save content to the knowledge base", "parameters": {"type": "object", "properties": {"topic": {"type": "string"}, "content": {"type": "string"}}, "required": ["topic", "content"]}}},
        {"type": "function", "function": {"name": "json_tool", "description": "Parse, format, or query JSON data", "parameters": {"type": "object", "properties": {"data": {"type": "string"}, "operation": {"type": "string"}}, "required": ["data"]}}},
        {"type": "function", "function": {"name": "jira_get_issue", "description": "Get details of a Jira issue", "parameters": {"type": "object", "properties": {"issue_key": {"type": "string"}}, "required": ["issue_key"]}}},
        {"type": "function", "function": {"name": "jira_search_issues", "description": "Search Jira issues with JQL", "parameters": {"type": "object", "properties": {"jql": {"type": "string"}}, "required": ["jql"]}}},
        {"type": "function", "function": {"name": "jira_list_sprint_issues", "description": "List issues in the current sprint", "parameters": {"type": "object", "properties": {}}}},
        {"type": "function", "function": {"name": "jira_add_comment", "description": "Add a comment to a Jira issue", "parameters": {"type": "object", "properties": {"issue_key": {"type": "string"}, "comment": {"type": "string"}}, "required": ["issue_key", "comment"]}}},
        {"type": "function", "function": {"name": "jira_transition_issue", "description": "Transition a Jira issue to a new status", "parameters": {"type": "object", "properties": {"issue_key": {"type": "string"}, "status": {"type": "string"}}, "required": ["issue_key", "status"]}}},
        {"type": "function", "function": {"name": "jira_create_issue", "description": "Create a new Jira issue", "parameters": {"type": "object", "properties": {"summary": {"type": "string"}, "description": {"type": "string"}, "issue_type": {"type": "string"}}, "required": ["summary"]}}},
    ]
    return base_tools[:n]


def test_tool_call(model: str, num_ctx: int, tools: list) -> dict:
    """Test if a model makes a native tool_call with the given tools."""
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful coding assistant. Be concise."},
            {"role": "user", "content": "List the files in the current directory."},
        ],
        "tools": tools,
        "stream": False,
        "options": {"num_ctx": num_ctx, "temperature": 0},
    }

    start = time.perf_counter()
    try:
        result = ollama_request("/api/chat", payload, timeout=180)
        elapsed = time.perf_counter() - start

        msg = result.get("message", {})
        tool_calls = msg.get("tool_calls") or []
        content = msg.get("content", "")
        has_tool_calls = len(tool_calls) > 0

        return {
            "model": model,
            "num_tools": len(tools),
            "num_ctx": num_ctx,
            "has_tool_calls": has_tool_calls,
            "tool_calls_count": len(tool_calls),
            "first_tool": tool_calls[0]["function"]["name"] if tool_calls else None,
            "content_preview": content[:120] if content else "",
            "wall_time_s": round(elapsed, 2),
        }
    except Exception as e:
        elapsed = time.perf_counter() - start
        return {
            "model": model,
            "num_tools": len(tools),
            "num_ctx": num_ctx,
            "has_tool_calls": False,
            "tool_calls_count": 0,
            "first_tool": None,
            "content_preview": f"ERROR: {e}",
            "wall_time_s": round(elapsed, 2),
        }


def run_tool_calling_test(model: str, num_ctx: int) -> list:
    """Test tool calling reliability with increasing tool counts."""
    print(f"\n{'='*60}")
    print(f"  Tool Calling Test: {model} @ num_ctx={num_ctx}")
    print(f"{'='*60}")

    # Warm up the model first
    print("  Warming up model...")
    try:
        ollama_request("/api/generate", {
            "model": model, "prompt": "Hi", "stream": False,
            "options": {"num_ctx": num_ctx, "num_predict": 1},
        })
    except Exception:
        pass

    results = []
    for n_tools in [1, 5, 12, 28]:
        tools = _make_tool_defs(n_tools)
        print(f"\n  Testing with {n_tools} tools...")
        r = test_tool_call(model, num_ctx, tools)
        results.append(r)

        status = "\u2713 TOOL_CALL" if r["has_tool_calls"] else "\u2717 TEXT"
        tool_name = f" -> {r['first_tool']}" if r["first_tool"] else ""
        print(f"    {status} ({r['wall_time_s']}s){tool_name}")
        if not r["has_tool_calls"] and r["content_preview"]:
            print(f"    Content: {r['content_preview'][:80]}")

    return results


def run_benchmark(model: str, num_ctx: int):
    """Run the full benchmark suite for a model."""
    print(f"\n{'='*60}")
    print(f"  Model: {model}  |  num_ctx: {num_ctx}")
    print(f"{'='*60}")

    results = []

    # --- Test 1: Cold start ---
    print("\n[1/4] Unloading all models for cold-start test...")
    unload_all_models()
    time.sleep(1)

    print("  Running cold-start benchmark...")
    r = bench_single(model, num_ctx, "Say hello in one word.", "cold_start")
    results.append(r)
    print(f"  Cold start: {r['wall_time_s']}s | Gen: {r['gen_tps']} t/s")

    # --- Test 2: Warm (simple question, no tools) ---
    print("\n[2/4] Warm simple question...")
    r = bench_single(model, num_ctx, "What is 2+2? Answer in one word.", "warm_simple")
    results.append(r)
    print(f"  Warm simple: {r['wall_time_s']}s | Gen: {r['gen_tps']} t/s")

    # --- Test 3: Warm with a system-prompt-sized context ---
    # Simulate the actual agent load: ~1500 token system prompt + user message
    system_prompt_sim = (
        "You are a helpful AI assistant. " * 50  # ~500 tokens
        + "The user needs help with coding tasks. "
        + "You have access to tools: read_file, write_file, grep_search, "
        + "list_directory, run_shell_command, git_status, git_diff, git_commit, "
        + "analyze_code_structure, explore_codebase, search_knowledge_base, "
        + "web_search, fetch_url, python_exec, calculator, datetime_now, "
        + "json_tool, draft_message, jira_get_issue, jira_search_issues, "
        + "jira_list_sprint_issues, jira_add_comment, jira_transition_issue, "
        + "jira_create_issue, glob_search, edit_file, ingest_to_kb. "
    )
    big_prompt = system_prompt_sim + "\n\nUser: What is the capital of France? One word."
    print("\n[3/4] Warm with ~1500-token prompt (simulates agent load)...")
    r = bench_single(model, num_ctx, big_prompt, "warm_big_prompt")
    results.append(r)
    print(
        f"  Warm big prompt: {r['wall_time_s']}s | "
        f"Prompt eval: {r['prompt_eval_tps']} t/s | Gen: {r['gen_tps']} t/s"
    )

    # --- Test 4: Warm, same prompt again (test KV cache reuse) ---
    print("\n[4/4] Same big prompt again (KV cache reuse test)...")
    r = bench_single(model, num_ctx, big_prompt, "warm_cached")
    results.append(r)
    print(
        f"  Cached prompt: {r['wall_time_s']}s | "
        f"Prompt eval: {r['prompt_eval_tps']} t/s | Gen: {r['gen_tps']} t/s"
    )

    # --- Summary ---
    print(f"\n{'─'*60}")
    print(f"  SUMMARY: {model} @ num_ctx={num_ctx}")
    print(f"{'─'*60}")
    print(f"  {'Test':<20} {'Wall Time':>10} {'Prompt t/s':>12} {'Gen t/s':>10}")
    print(f"  {'─'*52}")
    for r in results:
        print(
            f"  {r['label']:<20} {r['wall_time_s']:>9}s "
            f"{r['prompt_eval_tps']:>11} {r['gen_tps']:>9}"
        )
    print()

    return results


def main():
    parser = argparse.ArgumentParser(description="Local LLM performance benchmark")
    parser.add_argument("--model", default="mistral:7b", help="Model to benchmark")
    parser.add_argument("--num-ctx", type=int, default=8192, help="Context window size")
    parser.add_argument("--all", action="store_true", help="Benchmark all models")
    parser.add_argument("--tools", action="store_true", help="Run tool-calling reliability test")
    parser.add_argument(
        "--endpoint", default=None,
        help="Override API endpoint (e.g. http://localhost:8080 for llama-server)",
    )
    parser.add_argument(
        "--compare-ctx",
        action="store_true",
        help="Compare context sizes: 2048, 4096, 8192, 16384, 32768",
    )
    args = parser.parse_args()

    if args.endpoint:
        global OLLAMA_URL
        OLLAMA_URL = args.endpoint.rstrip("/")

    # Check Ollama is running
    try:
        urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=5)
    except Exception:
        print("ERROR: Ollama is not running. Start it with: ollama serve")
        sys.exit(1)

    print("Ollama Agent Performance Benchmark")
    print("=" * 60)

    if args.tools:
        models = ALL_MODELS if args.all else [args.model]
        all_tool_results = []
        for model in models:
            results = run_tool_calling_test(model, args.num_ctx)
            all_tool_results.extend(results)
        print(f"\n{'='*70}")
        print("  TOOL CALLING SUMMARY")
        print(f"{'='*70}")
        print(f"  {'Model':<25} {'Tools':>5} {'Result':>8} {'Time':>7}")
        print(f"  {'─'*50}")
        for r in all_tool_results:
            status = "✓ CALL" if r["has_tool_calls"] else "✗ TEXT"
            print(f"  {r['model']:<25} {r['num_tools']:>5} {status:>8} {r['wall_time_s']:>6}s")
    elif args.compare_ctx:
        print(f"\nComparing context sizes for {args.model}...")
        for ctx in [2048, 4096, 8192, 16384, 32768]:
            run_benchmark(args.model, ctx)
    elif args.all:
        for model in ALL_MODELS:
            run_benchmark(model, args.num_ctx)
    else:
        run_benchmark(args.model, args.num_ctx)

    print("\nDone!")


if __name__ == "__main__":
    main()
