"""Offline test of the Anthropic, OpenAI and Gemini adapters of run_prototype.py.

Builds real SDK response objects (tool call, then final JSON) and a fake client, so the agent loop is exercised
without network or API keys. Run: python tests/test_providers.py (needs anthropic, openai, google-genai).
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_prototype as rp  # noqa: E402


class FakeTools:
    def __init__(self):
        self.allowed = ["documents.get_claim_attachments"]
        self.schemas = {"documents.get_claim_attachments": {"description": "Get attachments. Use when reading.",
                        "schema": {"type": "object", "properties": {"claim_id": {"type": "string"}}, "required": ["claim_id"]}}}
        self.max_turns, self.calls = 4, []

    async def call(self, full, args, step):
        self.calls.append((full, dict(args)))
        return {"attachments": [{"id": "A1", "text": "quote 640 €"}]}


FINAL = json.dumps({"perils": ["water"], "escalate": False, "reasons": "ok"})


def fake(responses):
    it = iter(responses)
    return lambda **kw: next(it)


def anthropic_case():
    from anthropic.types import Message
    p = object.__new__(rp.AnthropicProvider)
    base = {"id": "m", "type": "message", "role": "assistant", "model": "x", "stop_sequence": None,
            "usage": {"input_tokens": 10, "output_tokens": 5}}
    r1 = Message.model_validate({**base, "stop_reason": "tool_use", "content": [
        {"type": "tool_use", "id": "tu1", "name": "documents__get_claim_attachments", "input": {"claim_id": "C-1"}}]})
    r2 = Message.model_validate({**base, "stop_reason": "end_turn", "content": [{"type": "text", "text": FINAL}]})
    p.client = type("C", (), {"messages": type("M", (), {"create": staticmethod(fake([r1, r2]))})()})()
    return p


def openai_case():
    from openai.types.chat import ChatCompletion
    p = object.__new__(rp.OpenAIProvider)
    base = {"id": "c", "object": "chat.completion", "created": 0, "model": "x",
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}}
    r1 = ChatCompletion.model_validate({**base, "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {
        "role": "assistant", "content": None, "tool_calls": [{"id": "t1", "type": "function", "function": {
            "name": "documents__get_claim_attachments", "arguments": json.dumps({"claim_id": "C-1"})}}]}}]})
    r2 = ChatCompletion.model_validate({**base, "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": FINAL}}]})
    p.client = type("C", (), {"chat": type("Ch", (), {"completions": type("Co", (), {"create": staticmethod(fake([r1, r2]))})()})()})()
    return p


def gemini_case():
    from google.genai import types as T
    p = object.__new__(rp.GeminiProvider)
    p.types = T
    um = T.GenerateContentResponseUsageMetadata(prompt_token_count=10, candidates_token_count=5)
    r1 = T.GenerateContentResponse(candidates=[T.Candidate(content=T.Content(role="model", parts=[
        T.Part(function_call=T.FunctionCall(name="documents__get_claim_attachments", args={"claim_id": "C-1"}))]))], usage_metadata=um)
    r2 = T.GenerateContentResponse(candidates=[T.Candidate(content=T.Content(role="model", parts=[T.Part.from_text(text=FINAL)]))], usage_metadata=um)
    p.client = type("C", (), {"models": type("Mo", (), {"generate_content": staticmethod(fake([r1, r2]))})()})()
    return p


async def main():
    failures = 0
    for name, build in [("anthropic", anthropic_case), ("openai", openai_case), ("gemini", gemini_case)]:
        tools = FakeTools()
        try:
            text, usage = await build().run("model-x", "system", "user", tools, "T2", {})
            ok = json.loads(text)["perils"] == ["water"] and tools.calls == [("documents.get_claim_attachments", {"claim_id": "C-1"})] \
                and usage == {"input_tokens": 20, "output_tokens": 10}
        except Exception as e:  # noqa: BLE001
            ok, text = False, repr(e)
        failures += not ok
        print(f"{'PASS' if ok else 'FAIL'} {name}" + ("" if ok else f": {text}"))
    return failures


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
