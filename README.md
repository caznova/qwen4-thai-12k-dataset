# qwen4-thai-12k-dataset

Private archival dataset of **12,000 Thai / bilingual / reasoning / coding / anti-CJK-trap prompts and teacher-distilled dialogues** extracted from `qwen4-thai-uptrain` (`stage2-12000`, teacher `google/gemma-4-31B-it` `nf4`).

## Summary

| Split | Rows | File | Size |
|---|---:|---|---:|
| Planned Prompt Pool | 12,000 | `data/prompt_pool.json` | 11.3 MiB |
| Accepted Train | 11,519 | `data/train.jsonl` | 51.4 MiB |
| Accepted Val | 249 | `data/val.jsonl` | 1.1 MiB |
| Rejected | 232 | `data/rejected.jsonl` | 1.1 MiB |
| **Total Accounted** | **12,000** | `train + val + rejected` (disjoint) | — |

## Category Distribution

| Category | Prompt Pool | Train | Val | Rejected |
|---|---:|---:|---:|---:|
| `thai_reasoning` | 2,000 | 1,963 | 37 | 0 |
| `thai_general` | 2,000 | 1,946 | 53 | 1 |
| `thai_coding` | 2,000 | 1,961 | 36 | 3 |
| `en_th_bilingual` | 2,000 | 1,944 | 49 | 7 |
| `anti_cjk_trap` | 2,000 | 1,742 | 37 | 221 |
| `en_anchor` | 2,000 | 1,963 | 37 | 0 |
| **Total** | **12,000** | **11,519** | **249** | **232** |

## Repository Layout

- `data/prompt_pool.json`: All 12,000 planned prompts (`prompt_id`, `category`, `user_prompt`, `system_prompt`, teacher metadata).
- `data/train.jsonl` & `data/val.jsonl`: Accepted teacher-distilled dialogues (`prompt_id`, `category`, `source`, `messages`, `generation`). Verified 100% lossless union of the original 6,000 `part_*.jsonl` shards (`11,768` rows, `0` diffs).
- `data/rejected.jsonl`: The 232 rejected samples (predominantly `forbidden_scripts` CJK/encoding leaks) with rejection metadata.
- `data/progress.json`: Stage-1 completion record.
- `artifacts/vocab_mask.json`: Qwen4 vocabulary suppression mask (`vocab_size=248320`, `suppress_count=113740`, `keep_count=134580`).
- `manifest.json`: Stage-1 generation parameters (`google/gemma-4-31B-it`, `nf4`, `max_new_tokens=1024`, `seed=42`, source commit `842da3794eaa0b77d5f08bae87a17459d91ff475`).
- `reports/`: Deterministic split verification (`verify-report.txt`, `preflight-report.json`, `verify_split.py`) and Stage-1 quality gate audit (`quality-gate-report.md`, `quality-gate.json`, `broken-ids.json` listing 55 optional exclusion IDs).
- `SHA256SUMS.txt`: Checksums for all data, artifact, and report files.

## Verification

```bash
shasum -a 256 -c SHA256SUMS.txt
```
