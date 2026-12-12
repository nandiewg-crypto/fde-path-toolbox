"""Code steps of the prototype: engagement/03-build/hooks.py

One async function per `code` step of agent-spec.yaml (`hook:` name). Each receives the case state
(state["input"] plus the outputs of earlier steps under their step IDs) and `call_tool(name, args)`, an async
function calling the MCP mock servers ("server.tool"). Return a dict, stored under state[<step id>].
Deterministic business rules belong here, not in prompts.
"""

TOOLS = []  # MCP tools the hooks call, e.g. ["claims.get_claim_for_triage"], so the runner starts their servers


async def example_hook(state, call_tool):
    record = await call_tool("server.tool_name", {"id": state["input"]["id"]})
    return {"record": record}
