# OMP commands

| In OMP | What it does |
|---|---|
| `/elivibe` | Ask for a distinct explanation of the latest applicable handoff. Default mode is **Manual**: nothing is added automatically. |
| `/elivibe Why isn't a passing checksum enough?` | Ask a specific question. `/elivibe explain` and `/elivibe explain <question>` also work; use the latter if the question starts with a command word. |
| `/elivibe more` | Go deeper on the latest applicable eliVibe explanation. Its original handoff must still be available. If it isn't, supply the relevant non-sensitive facts in a self-contained `/elivibe explain <question>` and follow up in the same conversation. |
| `/elivibe light` | For later tasks on this session branch, teach only when a meaningful gap warrants it. |
| `/elivibe full` | For later tasks on this session branch, explain meaningful technical handoffs after the ordinary report. |
| `/elivibe manual` or `/elivibe off` | Disable automatic explanations. Explicit commands still work in both modes (and in Light and Full). `/elivibe mode <mode>` is an equivalent setter. |
| `/elivibe depth auto`, `brief`, or `detailed` | Fit the explanation to the task, focus on the key distinction, or show connected concepts and consequences. `adaptive` is an alias for `auto`, the default. |
| `/elivibe status` or `/elivibe help` | Inspect settings or command usage without asking the model. |
| `/elivibe settings` | Open the terminal mode/depth picker. Cancel to leave settings unchanged. If the picker is unavailable, use the text commands shown instead. |

Manual and Off control automatic explanations within the active plugin; they do not disable or uninstall it. To remove its commands from new sessions, [disable or uninstall the OMP plugin](installation.md#omp-plugin).

Light and Full add instructions to ordinary turns, not a separate judgment or model request. Your selected depth applies in both modes. An explicit explanation or `more` is another ordinary turn using the active OMP model and conversation; it can include more context than the report alone. Say “skip eliVibe for this reply” or ask for an exact output format to keep that reply free of a supplement. The report is the source account; eliVibe does not approve actions or independently verify conclusions.
