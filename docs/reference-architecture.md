# Reference architecture: an enterprise agent in production

A vendor-neutral view of what runs around an agent once it is in production. It is a checklist of layers, not a stack to copy: pick per layer what the client already runs, under their residency and security constraints (step 04), and keep the **simplest pattern that holds** (step 03). Adapted from a shared FDE architecture diagram (S9), with the vendor products replaced by options.

```mermaid
flowchart TB
  U["1 · Users and interface<br/>chat, upload, review queue, admin metrics"] --> API["2 · API layer<br/>authenticated endpoints, tenant context"]
  API --> GI["4a · Input guardrails"]
  GI --> ORC["3 · Orchestration<br/>workflow or agent (step 03 pattern)"]
  ORC <--> TOOLS["5 · Tools<br/>MCP servers per system"]
  ORC <--> KN["6 · Knowledge and RAG<br/>ingestion, chunks, embeddings, index"]
  ORC <--> LLM["Model endpoints<br/>per role (step 03)"]
  ORC --> GO["4b · Output guardrails"]
  GO --> U
  ORC --> HITL["7 · Human in the loop<br/>approval queue, decisions, audit log"]
  HITL --> U
  ORC -.-> OBS["8 · Observability<br/>traces, metrics, cost, alerts"]
  TOOLS -.-> OBS
  KN -.-> OBS
```

## Layers

| # | Layer | What it does | Typical options | Designed in |
|---|---|---|---|---|
| 1 | **Users and interface** | Where users trigger the agent, see its output with reasons, override it, review pending approvals; admin view of metrics | Existing business tool (side panel, ticket view), chat UI, email or queue trigger | 03 (interaction), 05 (interaction design) |
| 2 | **API layer** | Authenticated entry points (chat, upload, ingest, approvals, metrics), tenant and user context, rate limits | Client API gateway, a small service (Python, Node), serverless functions | 04, 09 |
| 3 | **Orchestration** | Runs the target-state workflow: code steps, agent steps, routing, memory, structured outputs | Plain code with model calls (default), a workflow engine, an agent framework only when the pattern needs it | 03 `fde-target-state`, 06 `fde-agent-spec` |
| 4a | **Input guardrails** | Before the model: prompt-injection detection, sensitive or out-of-scope request blocking, personal-data detection, triggering HITL for sensitive actions | Rules and classifiers in code, a guardrail service, a small model classifier | 05 (critical errors, entitlements), 06 (global rules) |
| 4b | **Output guardrails** | After the model: personal-data and secret leakage filters, schema and field validation in code, mandatory citations for grounded answers, tenant-specific rules | Validation code, filters, policy checks; never "the model checks itself" alone | 05, 06, 07 (graders) |
| 5 | **Tools** | Task-shaped access to the client's systems with entitlements read / write / never, audit for writes | MCP servers, one per source system | 04 `fde-mcp-designer`, `fde-mcp-scaffolder` |
| 6 | **Knowledge and RAG** | Document storage, ingestion (extract, chunk, embed), vector or hybrid index, retrieval with permissions and freshness, processing status | Object storage, a background ingestion worker, a vector index (dedicated or in the existing database), hybrid search | 03 (is RAG needed?), 04 (platform), 07 (retrieval evals) |
| 7 | **Human in the loop and audit** | Approval requests for sensitive actions, queue, approve / reject, decision recorded with who and when; guardrail blocks logged | A table and a queue in the existing database, the client's ticketing or workflow tool | 03 (review steps), 05 (HITL and reduction rules), 12 |
| 8 | **Observability** | Traces of each case (steps, tool calls, model calls), latency, tokens and cost, errors, guardrail events, feedback; alerts | OpenTelemetry-compatible tracing, an LLM observability tool, the client's monitoring stack | 04 checklist §7, 09, 10, 13 |

Data stores usually needed: documents (object storage), embeddings (index), and a relational store for document metadata, conversation memory, approvals, user feedback, audit events and guardrail logs.

## Design rules
- **Guardrails are code first.** Anything checkable (a field, an action, a pattern of personal data) is checked by code; model-based checks add coverage, never replace it. Critical errors are never caught by a model alone (step 05).
- **"Hallucination control" is not a component.** It becomes verifiable controls: answers grounded in retrieved sources, citations checked, fields validated, and the faithfulness metrics of the [eval metrics map](eval-metrics-map.md).
- **RAG only when the knowledge needs it.** If the agent reads a handful of fixed documents, load them as knowledge files (step 06); build an ingestion pipeline when documents are many, change often or need permissions.
- **Retrieval respects permissions and freshness**: a user only retrieves what they may read, from the current version of a document.
- **HITL is a service, not a comment in the prompt**: requests, decisions and their audit trail are stored and reviewable.
- **One platform per enterprise or business unit** (S1): layers 2, 4, 5, 6, 7 and 8 serve the next agents too.
- **Every layer is observable**: a case can be replayed from its trace, which is how shadow mode (step 10) and maintenance (step 13) work.

## Questions to settle with the client (step 04)
| Layer | Question |
|---|---|
| 1 | Where do users already work? Can the output appear there instead of a new UI? |
| 3 | Does the pattern really need an agent framework, or is plain code with model calls enough? |
| 4 | Which requests must be blocked or sent to a human? Which data must never leave the answer? |
| 6 | How many documents, how often updated, who may read what? |
| 7 | Which actions need approval, by whom, within what delay? |
| 8 | Which tracing and monitoring tools already exist? Who watches the alerts? |
