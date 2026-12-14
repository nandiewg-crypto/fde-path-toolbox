#!/usr/bin/env python3
"""Run the agent prototype on demo cases, following the target-state pattern (FDE step 06).

Usage:
  python run_prototype.py --spec agent-spec.yaml --prompts prompts/ --servers mcp-servers/ --hooks hooks.py \
      --cases cases.jsonl --provider anthropic|openai|gemini|replay [--out runs/] [--max-turns 8]

- code steps run the matching function of hooks.py: `async def <hook>(state, call_tool) -> dict`
- agent steps call the model of their role with the step's system prompt and ONLY the step's tools (from MCP servers)
- human_review steps mark the case as pending review
- an agent step that sets `escalate: true` stops the case and records the escalation
Every run writes, per case, a JSON trace and a readable Markdown trace, plus summary.md with the spec version,
prompt hashes, provider, models, cost tokens and the `not_yet_production` list.

Providers read keys from the environment: ANTHROPIC_API_KEY, OPENAI_API_KEY, GEMINI_API_KEY (or GOOGLE_API_KEY).
`replay` needs no key: it replays `replay.<step>` from each case (tool calls are still executed on the mocks),
for CI and offline demos. MCP servers are started from <servers>/<name>/mock_server.py over stdio.
"""
import argparse
import asyncio
import datetime as dt
import importlib.util
import inspect
import json
import re
import sys
import time
from contextlib import AsyncExitStack
from pathlib import Path

try:
    import yaml
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError as e:
    sys.exit(f"Missing dependency ({e.name}): pip install pyyaml 'mcp>=1.0'")


# ---------- MCP ----------
class Tools:
    def __init__(self):
        self.sessions, self.schemas, self.events = {}, {}, []

    async def start(self, stack, servers_dir, needed):
        for server in sorted({t.split(".", 1)[0] for t in needed}):
            path = Path(servers_dir) / server / "mock_server.py"
            if not path.exists():
                sys.exit(f"Mock server not found: {path} (generate it with fde-mcp-scaffolder)")
            params = StdioServerParameters(command=sys.executable, args=[path.name], cwd=str(path.parent))
            r, w = await stack.enter_async_context(stdio_client(params))
            s = await stack.enter_async_context(ClientSession(r, w))
            await s.initialize()
            self.sessions[server] = s
            for t in (await s.list_tools()).tools:
                schema = getattr(t, "input_schema", None) or getattr(t, "inputSchema", None) or {"type": "object"}
                self.schemas[f"{server}.{t.name}"] = {"description": t.description or "", "schema": schema}

    async def call(self, full, args, step):
        server, name = full.split(".", 1)
        t0 = time.time()
        res = await self.sessions[server].call_tool(name, args or {})
        text = "".join(getattr(c, "text", "") for c in res.content)
        try:
            out = json.loads(text)
        except ValueError:
            out = {"text": text}
        err = getattr(res, "is_error", getattr(res, "isError", False))
        self.events.append({"type": "tool_call", "step": step, "tool": full, "args": args, "result": out,
                            "error": bool(err), "latency_s": round(time.time() - t0, 3)})
        return out


def wire_name(full):
    return full.replace(".", "__")


# ---------- Providers ----------
class Provider:
    name = "base"

    async def run(self, model, system, user, tools, step, case):
        raise NotImplementedError


class ReplayProvider(Provider):
    name = "replay"

    async def run(self, model, system, user, tools, step, case):
        rep = (case.get("replay") or {}).get(step)
        if rep is None:
            raise RuntimeError(f"case {case.get('id')}: no replay output for step {step}")
        for c in rep.get("tool_calls") or []:
            if c["tool"] not in tools.allowed:
                raise RuntimeError(f"replay calls {c['tool']} which step {step} is not allowed to use")
            await tools.call(c["tool"], c.get("args"), step)
        return json.dumps(rep["output"]), {"input_tokens": 0, "output_tokens": 0}


class AnthropicProvider(Provider):
    name = "anthropic"

    def __init__(self):
        import anthropic
        self.client = anthropic.Anthropic()

    async def run(self, model, system, user, tools, step, case):
        defs = [{"name": wire_name(t), "description": tools.schemas[t]["description"], "input_schema": tools.schemas[t]["schema"]}
                for t in tools.allowed]
        msgs, usage = [{"role": "user", "content": user}], {"input_tokens": 0, "output_tokens": 0}
        for _ in range(tools.max_turns):
            kw = {"model": model, "max_tokens": 4096, "system": system, "messages": msgs}
            if defs:
                kw["tools"] = defs
            resp = await asyncio.to_thread(self.client.messages.create, **kw)
            usage["input_tokens"] += resp.usage.input_tokens
            usage["output_tokens"] += resp.usage.output_tokens
            if resp.stop_reason != "tool_use":
                return "".join(b.text for b in resp.content if b.type == "text"), usage
            msgs.append({"role": "assistant", "content": resp.content})
            results = []
            for b in resp.content:
                if b.type == "tool_use":
                    out = await tools.call(b.name.replace("__", ".", 1), b.input, step)
                    results.append({"type": "tool_result", "tool_use_id": b.id, "content": json.dumps(out)})
            msgs.append({"role": "user", "content": results})
        raise RuntimeError(f"step {step}: max turns reached")


class OpenAIProvider(Provider):
    name = "openai"

    def __init__(self):
        import openai
        self.client = openai.OpenAI()

    async def run(self, model, system, user, tools, step, case):
        defs = [{"type": "function", "function": {"name": wire_name(t), "description": tools.schemas[t]["description"],
                                                  "parameters": tools.schemas[t]["schema"]}} for t in tools.allowed]
        msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        usage = {"input_tokens": 0, "output_tokens": 0}
        for _ in range(tools.max_turns):
            kw = {"model": model, "messages": msgs}
            if defs:
                kw["tools"] = defs
            resp = await asyncio.to_thread(self.client.chat.completions.create, **kw)
            usage["input_tokens"] += resp.usage.prompt_tokens
            usage["output_tokens"] += resp.usage.completion_tokens
            m = resp.choices[0].message
            if not m.tool_calls:
                return m.content or "", usage
            msgs.append(m.model_dump(exclude_none=True))
            for tc in m.tool_calls:
                out = await tools.call(tc.function.name.replace("__", ".", 1), json.loads(tc.function.arguments or "{}"), step)
                msgs.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(out)})
        raise RuntimeError(f"step {step}: max turns reached")


class GeminiProvider(Provider):
    name = "gemini"

    def __init__(self):
        from google import genai
        from google.genai import types
        self.client, self.types = genai.Client(), types

    async def run(self, model, system, user, tools, step, case):
        T = self.types
        decls = [T.FunctionDeclaration(name=wire_name(t), description=tools.schemas[t]["description"],
                                       parameters_json_schema=tools.schemas[t]["schema"]) for t in tools.allowed]
        config = T.GenerateContentConfig(system_instruction=system, tools=[T.Tool(function_declarations=decls)] if decls else None,
                                         automatic_function_calling=T.AutomaticFunctionCallingConfig(disable=True))
        contents = [T.Content(role="user", parts=[T.Part.from_text(text=user)])]
        usage = {"input_tokens": 0, "output_tokens": 0}
        for _ in range(tools.max_turns):
            resp = await asyncio.to_thread(self.client.models.generate_content, model=model, contents=contents, config=config)
            um = resp.usage_metadata
            usage["input_tokens"] += (um.prompt_token_count or 0) if um else 0
            usage["output_tokens"] += (um.candidates_token_count or 0) if um else 0
            calls = resp.function_calls or []
            if not calls:
                return resp.text or "", usage
            contents.append(resp.candidates[0].content)
            parts = []
            for fc in calls:
                out = await tools.call(fc.name.replace("__", ".", 1), dict(fc.args or {}), step)
                parts.append(T.Part.from_function_response(name=fc.name, response={"result": out}))
            contents.append(T.Content(role="user", parts=parts))
        raise RuntimeError(f"step {step}: max turns reached")


PROVIDERS = {"replay": ReplayProvider, "anthropic": AnthropicProvider, "openai": OpenAIProvider, "gemini": GeminiProvider}


MASKS = {"email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "phone": re.compile(r"(?<!\w)\+?\d[\d .-]{8,}\d(?!\w)"),
         "iban": re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b")}


def apply_output_guardrails(spec, step_id, out):
    """Code output guardrails (reference architecture, layer 4b): mask patterns in declared fields. Returns events."""
    events = []
    for g in spec.get("output_guardrails") or []:
        if step_id not in (g.get("steps") or []):
            continue
        n = 0
        for field in g.get("fields") or []:
            if isinstance(out.get(field), str):
                for kind in g.get("mask") or []:
                    out[field], k = MASKS[kind].subn("[masked]", out[field])
                    n += k
        events.append({"type": "guardrail", "step": step_id, "guardrail": g.get("id"), "masked": n})
    return events


def parse_json(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        raise ValueError("model did not return a JSON object")
    return json.loads(m.group(0))


# ---------- Runner ----------
async def run_case(case, spec, prompts, hooks, tools, provider):
    state = {"case_id": case.get("id"), "input": case.get("input") or {}}
    tools.events = []
    status, t0, usage_total = "completed", time.time(), {"input_tokens": 0, "output_tokens": 0}
    for st in spec["steps"]:
        sid, owner = st["id"], st["owner"]
        tools.allowed = st.get("tools") or []
        try:
            if owner == "code":
                fn = getattr(hooks, st["hook"])
                upd = fn(state, lambda t, a, _s=sid: tools.call(t, a, _s))
                upd = await upd if inspect.isawaitable(upd) else upd
                state[sid] = upd or {}
                tools.events.append({"type": "code_step", "step": sid, "hook": st["hook"], "output": state[sid]})
            elif owner == "agent":
                model = spec["models"][st["model_role"]]
                user = json.dumps({k: v for k, v in state.items() if k != "case_id"}, ensure_ascii=False, indent=2)
                text, usage = await provider.run(model, prompts[sid], f"Case data so far:\n{user}", tools, sid, case)
                for k in usage:
                    usage_total[k] += usage[k]
                out = parse_json(text)
                guard_events = apply_output_guardrails(spec, sid, out)
                missing = [f for f in (st.get("output_schema") or {}) if f not in out]
                tools.events.append({"type": "agent_step", "step": sid, "model": model, "output": out, "usage": usage,
                                     "missing_fields": missing})
                tools.events.extend(guard_events)
                state[sid] = out
                if missing:
                    status = f"invalid output at {sid}"
                    break
                if out.get("escalate"):
                    status = f"escalated at {sid}"
                    break
            elif owner in ("human_review", "human"):
                tools.events.append({"type": "pending_review", "step": sid, "reviewer": st.get("reviewer")})
                status = f"pending review at {sid} ({st.get('reviewer', 'human')})"
        except Exception as e:  # noqa: BLE001 (prototype: record and continue with next case)
            tools.events.append({"type": "error", "step": sid, "error": str(e)})
            status = f"error at {sid}: {e}"
            break
    return {"case_id": case.get("id"), "status": status, "duration_s": round(time.time() - t0, 2), "usage": usage_total,
            "state": state, "events": tools.events, "expected": case.get("expected")}


def trace_md(r):
    L = [f"# Case {r['case_id']}: {r['status']}", "", f"Duration {r['duration_s']} s · tokens {r['usage']}", ""]
    for e in r["events"]:
        if e["type"] == "tool_call":
            L.append(f"- 🔧 **{e['step']}** `{e['tool']}` {json.dumps(e['args'], ensure_ascii=False)} → "
                     f"{json.dumps(e['result'], ensure_ascii=False)[:300]}{' ⚠️ error' if e['error'] else ''}")
        elif e["type"] == "code_step":
            L.append(f"- ⚙️ **{e['step']}** code `{e['hook']}` → {json.dumps(e['output'], ensure_ascii=False)[:300]}")
        elif e["type"] == "agent_step":
            out = dict(e["output"])
            reasons = out.pop("reasons", "")
            L.append(f"- 🤖 **{e['step']}** ({e['model']}) → {json.dumps(out, ensure_ascii=False)}")
            if reasons:
                L.append(f"  - _Reasons_: {reasons}")
            if e["missing_fields"]:
                L.append(f"  - ❌ missing fields: {e['missing_fields']}")
        elif e["type"] == "guardrail" and e.get("masked"):
            L.append(f"- 🛡️ **{e['step']}** output guardrail {e['guardrail']}: {e['masked']} value(s) masked")
        elif e["type"] == "pending_review":
            L.append(f"- 👤 **{e['step']}** pending review by {e.get('reviewer')}")
        elif e["type"] == "error":
            L.append(f"- ❌ **{e['step']}** {e['error']}")
    if r.get("expected"):
        L += ["", "**Expected (SME label):** " + json.dumps(r["expected"], ensure_ascii=False)]
    return "\n".join(L) + "\n"


async def main_async(a):
    spec = yaml.safe_load(Path(a.spec).read_text(encoding="utf-8"))
    pdir = Path(a.prompts)
    manifest = json.loads((pdir / "manifest.json").read_text(encoding="utf-8"))
    prompts = {sid: (pdir / f"{sid}.md").read_text(encoding="utf-8") for sid in manifest["prompts"]}
    hspec = importlib.util.spec_from_file_location("hooks", a.hooks)
    hooks = importlib.util.module_from_spec(hspec)
    hspec.loader.exec_module(hooks)
    cases = [json.loads(l) for l in Path(a.cases).read_text(encoding="utf-8").splitlines() if l.strip()]
    if a.case:
        cases = [c for c in cases if c.get("id") in a.case]
    provider = PROVIDERS[a.provider]()
    needed = {t for st in spec["steps"] for t in st.get("tools") or []} | set(getattr(hooks, "TOOLS", []))
    out = Path(a.out) / dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True, exist_ok=True)
    results = []
    async with AsyncExitStack() as stack:
        tools = Tools()
        tools.max_turns = a.max_turns
        await tools.start(stack, a.servers, needed)
        for c in cases:
            r = await run_case(c, spec, prompts, hooks, tools, provider)
            results.append(r)
            (out / f"{r['case_id']}.json").write_text(json.dumps(r, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
            (out / f"{r['case_id']}.md").write_text(trace_md(r), encoding="utf-8")
            print(f"{r['case_id']}: {r['status']}")
    L = [f"# Prototype run {out.name}", "", "> ⚠️ **Prototype, not production.** Not yet done: " + "; ".join(spec.get("not_yet_production") or []), "",
         f"Spec v{manifest['spec_version']} (sha {manifest['spec_sha']}) · prompts {manifest['prompts']} · provider {a.provider} · models {spec.get('models')}", "",
         "| Case | Status | Duration (s) | Tokens in/out | Trace |", "|---|---|---|---|---|"]
    L += [f"| {r['case_id']} | {r['status']} | {r['duration_s']} | {r['usage']['input_tokens']}/{r['usage']['output_tokens']} | [{r['case_id']}.md]({r['case_id']}.md) |" for r in results]
    (out / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Wrote {out}/summary.md")
    return 0 if all(not r["status"].startswith(("error", "invalid")) for r in results) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", required=True); ap.add_argument("--prompts", required=True)
    ap.add_argument("--servers", required=True); ap.add_argument("--hooks", required=True)
    ap.add_argument("--cases", required=True); ap.add_argument("--provider", choices=PROVIDERS, default="replay")
    ap.add_argument("--out", default="runs"); ap.add_argument("--max-turns", type=int, default=8)
    ap.add_argument("--case", nargs="*", help="run only these case IDs")
    sys.exit(asyncio.run(main_async(ap.parse_args())))


if __name__ == "__main__":
    main()
