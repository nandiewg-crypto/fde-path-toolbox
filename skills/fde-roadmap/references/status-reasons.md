# Writing status reasons (cards of the Kanban)

1–2 sentences, plain language, for a sponsor who has 10 seconds per card. Start with the conclusion.

| Column | Pattern | Example |
|---|---|---|
| Build | Value + readiness + next step | "High volume and judgment-heavy, with SOP and data ready. Next: discovery sessions with claims SMEs." |
| Delay | Blocker + what unblocks it | "Worth building, but the recovery tool has no API. Unblocked when the vendor export ships (expected Q2)." |
| Redirect · quick win | Cheaper option + why faster | "Rules are fully deterministic: a scheduled job in the CRM does it in days, without AI." |
| Backlog | Why not now + trigger to revisit | "Low volume today. Revisit if the new product line doubles requests." |

Do not:
- add facts absent from triage.json / use-cases.yaml;
- use scores as the reason ("2.4/3"): explain what is behind them;
- promise dates nobody gave.
