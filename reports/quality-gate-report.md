# qualitygate REPORT — stage2-12000 (2026-12-19)

Scope: 12,000 planned rows (train 11,519 / val 249 / rejected 232) from
prepared/data/stage1/ (train.jsonl, val.jsonl, rejected.jsonl; disjoint, union = 12,000).
Read-only; no training files modified. Scratch: qualitygate/ only.

Method: qualitygate/scan.py (stdlib-only) flags per assistant text (accepted rows incl.
rejected prompts' `response`): unclosed ``` fences, truncation markers (trailing `...`/`…`/
open `(`/`[`/TODO/TBD), literal backslash-n/t outside valid escapes, repeated Thai token
runs, >=5 `ๆ`, too-short. Private-sample check of each flag class; classify.py reconciles
flags with finish_reason + tail char evidence. Aggregate in qualitygate/quality-gate.json
(no raw text); broken ids in qualitygate/broken-ids.json.

## Findings (counts by split)
- finish_reason: eos 11,329 / max_new_tokens 671 (train+val+rejected).
- flagged_any: train 524 / val 13 / rejected 21 (a row may carry several flags).
- bad_bslash (literal \n or \t unescaped): train 316, val 7. 272 of 316 train rows finish
  eos and 188 do not end mid-word; samples show `\\n`, `\\t`, `\\neq`, `\\gcd`, `\\right` in
  prose and code alike. Intentional string-escape teaching, not truncation. WARNING.
- thai_moe (>=5 `ๆ`): train 153, val 4, rejected 21; only 15 finish max_new_tokens and 58
  end mid-token. Mostly stylistic (`ๆ` after short words). WARNING.
- fence_unclosed: train 35, val 1. ALL finish max_new_tokens; tails mid-word (24) or digit/
  punct (12) with the code block never closed. DEMONSTRABLY BROKEN.
- open-marker truncation (`(`/`[` left open at end): train 24 (19 max_new_tokens, 5 eos).
  The 5 eos rows end in complete sentences (false positives of paren detection). WARNING
  for eos ones; broken for max_new_tokens ones (19 rows).
- ellipsis end-of-answer: train 1 (244fbd7d6b8ab15d, eos) ends `...`. Ambiguous. WARNING.
- too_short: train 1 (en_th_bilingual, 71 chars, eos) — complete sentence. WARNING.
- thai_repeat (adjacent duplicate token runs >=2): 0 rows in all splits.
- No broken rows among rejected prompts.

## Broken vs warning
Demonstrably broken = unclosed fence (36, all max_new_tokens) + max_new_tokens open-marker
rows (20) + 1 eos ellipsis row (244fbd7d6b8ab15d) = 55 unique rows (train 53, val 2;
0.47% of accepted; fence∩open-marker overlap 2). Broken ids in broken-ids.json; cats
concentrated in thai_coding (40 of 53 train broken).
All other flags are warning-level and self-consistent with the data.

## Exclusion recommendation
Exclusion list ready (55 ids) but exclusion is NOT required: broken rows all finish
max_new_tokens (except one eos ellipsis), and the vocab-mask preflight already suppressed
113,740 tokens; a mid-token tail is tolerated by the stage2 recipe. Recommend KEEP all
11,768 accepted rows and let stage2 training proceed; re-check only if stage2 metrics show
tail-quality issues (then apply the 55-id list).

## Files
- qualitygate/scan.py, classify.py — reproducible checks (rerun: scan.py <root>; classify.py <root>)
- qualitygate/quality-gate.json — aggregate JSON with flagged IDs by split/category/finish and recommendation
- qualitygate/scan-results.json, classify.json, flag-ids.json — raw intermediate artifacts