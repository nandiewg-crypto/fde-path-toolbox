# Writing the Deployment Intent Note

**Reader:** an executive sponsor with 3 minutes. **Purpose:** get a decision, not inform.

## Rules
- **One page**: 450 words maximum, seven sections in the template order.
- **Lead with the problem in money, time or risk**, using the baseline from the ARD §5.1.
- **Every figure is traceable** to the ARD or the session findings; `note_check.py` verifies it. No new numbers.
- **Say what stays human.** Sponsors and works councils read "agent" as "replacement"; state the human review points (ARD §4).
- **Who is affected** names teams and roles, never individuals.
- **Risks**: the three that could stop the project (often access, data, an unresolved contradiction, a dependent workflow), each with a mitigation and an owner role.
- **Decision expected**: one explicit ask with a date. A note without an ask is a newsletter.
- **Estimates stay estimates**: write "≈" and say it will be confirmed with data.
- **Language**: the sponsor's language; plain words, no jargon (no "MCP", "evals", "hillclimb").

## Section sources
| Section | From |
|---|---|
| Problem | ARD §1 + §5.1 baseline |
| What we intend to deploy | ARD §3 + §4 |
| Scope | ARD §3 |
| Who is affected | ARD §2 actors, §3 dependent workflows, §7 roles |
| Success measure | ARD §5.1 baseline + §5.2 draft targets |
| Top risks | ARD §7.2, open contradictions, open questions with highest impact |
| Decision expected | FDE and DRI |

## French headings (when `--lang fr`)
Problème · Ce que nous voulons déployer · Périmètre · Qui est concerné · Mesure du succès · Principaux risques · Décision attendue
