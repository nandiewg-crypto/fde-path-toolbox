# Post-incident review · <agent> · <date>

Blameless. Facts with their source (trace id, log line, alert).

| Item | |
|---|---|
| Detected | <date time>, by <alert / user / QA> |
| Impact | <cases affected, customers, money, critical error?> |
| Rollback | <triggered? at what time, by whom, how long to act> |
| Release | <agent release, prompt hashes, model, SOP version> |

## Timeline
- <time> <event>

## Causes
- Immediate: <…>
- Underlying (why the evals, shadow mode or monitoring did not catch it): <…>

## Actions
| Action | Owner | Due | Type (eval case, grader, prompt, tool, SOP, monitoring, training) |
|---|---|---|---|

The failing cases are added to the next dataset version before the fix is released.
