# Claude Code receipt size check

2026-11-29 · Historical pre-v3.0.0 candidate measurement · Claude Code 2.1.332, Linux x64, native SDK mode. The [native fixture](../dev/native_claude.py) captured `/v1/messages` on loopback with the `claude-sonnet-4-6` model setting and scripted responses. No provider, actual credentials or trust changes were involved. Three fresh profiles used either the unmodified host or a local-scope marketplace install of the same adapter with the old or new receipt label.

The [adapter](../adapters/claude/hooks/register.js) changed `eliVibe turn receipt: ` to `eliVibe:`. It still generates a full random UUID for each receipt and matches the complete receipt in the latest user message of the same session. Both versions vetoed a controlled Read during explicit explanation and allowed the next ordinary Read. Four focused unit cases also passed after the change, including rejection of a receipt from a prior message or different session.

| Captured request | Unmodified host | Old label | Short label | Short minus old |
|---|---:|---:|---:|---:|
| Initial ordinary handoff request | 38,936 / 8,330 | 39,209 / 8,405 | 39,195 / 8,402 | −14 / −3 |
| Explicit explanation, first request | — | 42,382 / 9,071 | 42,354 / 9,065 | −28 / −6 |
| Explicit explanation, after denied Read | — | 42,546 / 9,113 | 42,518 / 9,107 | −28 / −6 |
| Next ordinary turn, first request | — | 42,948 / 9,223 | 42,906 / 9,214 | −42 / −9 |
| Next ordinary turn, after allowed Read | — | 43,068 / 9,258 | 43,026 / 9,249 | −42 / −9 |

Values are UTF-8 bytes / reference tokens over whole captured system and message text blocks, including textual tool results. Counts use [`tiktoken` 0.12.0](https://pypi.org/project/tiktoken/0.12.0/) `o200k_base` (cached vocabulary SHA-256 `446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d`). For pairing, scratch paths, the host's changing `cch` stamp, and the three observed random UUIDs were normalized by occurrence; each pair used the same full UUID and kept the original text framing. After normalization, only the receipt labels differed across the paired plugin captures. Dashes denote unmatched paths: the unmodified host has no eliVibe explanation and did not replay that turn.

The short label saves 14 bytes per appearance and three reference tokens per appearance in this capture. Earlier receipts still replay. This is a small text reduction, not a reduction in request count or evidence of Claude tokenizer usage, billing, latency, or model output quality. See the [measurement protocol](context-efficiency.md) for these distinctions.
