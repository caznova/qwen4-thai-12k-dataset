"""Stdlib-only independent verification of the Stage2 prepared root (assert-based, read-only).

usage: python -B verify_split.py <immutable snapshot> <prepared root>
"""
import hashlib
import json
import re
import sys
from pathlib import Path

src, prep = Path(sys.argv[1]), Path(sys.argv[2])
CANON = "a392d1ac4da48f3a1cfece3ea4dae35c79460f90c8cb37a0fac763211beb1f19"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
files = lambda root: {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}
PART = re.compile(r"part_(\d+)\.jsonl")


def load(path, label):
    out = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                assert row["prompt_id"] not in out, f"duplicate {row['prompt_id']} in {label}"
                out[row["prompt_id"]] = (row, line)
    return out


# A. immutable snapshot copy: byte-identical; only the split files are new
s_files, p_files = files(src), files(prep)
assert s_files <= p_files, sorted(s_files - p_files)
changed = [f for f in sorted(s_files) if sha(src / f) != sha(prep / f)]
assert not changed, changed
added = p_files - s_files
assert added == {"data/stage1/train.jsonl", "data/stage1/val.jsonl"}, sorted(added)

# B. authoritative journal (read from the immutable snapshot)
stage1 = src / "data/stage1"
acc = {}
for part in sorted(p for p in stage1.iterdir() if PART.fullmatch(p.name)):
    acc.update(load(part, part.name))
rej = load(stage1 / "rejected.jsonl", "rejected.jsonl")
pool = json.loads((stage1 / "prompt_pool.json").read_text(encoding="utf-8"))
planned = {i["prompt_id"] for i in pool["prompts"]}
progress = json.loads((stage1 / "progress.json").read_text(encoding="utf-8"))
assert len(planned) == len(pool["prompts"]) == progress["completed"] == 12000
assert (progress["accepted"], progress["rejected"]) == (11768, 232)
assert len(acc) == 11768 and len(rej) == 232
assert not acc.keys() & rej.keys()
assert acc.keys() | rej.keys() == planned
assert all("reason" not in r for r, _ in acc.values())

# C. split: disjoint, exact union, deterministic rule, metadata + raw bytes preserved
tr = load(prep / "data/stage1/train.jsonl", "train.jsonl")
va = load(prep / "data/stage1/val.jsonl", "val.jsonl")
assert not tr.keys() & va.keys(), "train/val overlap"
assert tr.keys() | va.keys() == acc.keys(), "train+val != accepted"
assert len(tr) + len(va) == 11768
assert not tr.keys() & rej.keys() and not va.keys() & rej.keys(), "rejected leaked into split"


def expected(pid):
    bucket = int.from_bytes(hashlib.sha256(pid.encode()).digest()[:8], "big")
    return "val" if bucket * 50 < 2**64 else "train"


for name, split in (("train", tr), ("val", va)):
    for pid, (row, line) in split.items():
        assert expected(pid) == name, f"split rule mismatch {pid}"
        assert row == acc[pid][0], f"metadata changed {pid}"
        assert line == acc[pid][1], f"raw bytes changed {pid}"

# D. mask: copy is byte-identical to the snapshot mask, canonical, and matches manifest
mask_src, mask_prep = sha(src / "artifacts/vocab_mask.json"), sha(prep / "artifacts/vocab_mask.json")
assert mask_src == mask_prep == CANON == json.loads((src / "manifest.json").read_text())["mask"]
mask = json.loads((prep / "artifacts/vocab_mask.json").read_text(encoding="utf-8"))

print("VERIFY OK")
print(f"source_files={len(s_files)} copied_identical={len(s_files)} added={sorted(added)}")
print(f"parts={sum(bool(PART.fullmatch(p.name)) for p in stage1.iterdir())}")
print(f"planned={len(planned)} accepted={len(acc)} rejected={len(rej)} train={len(tr)} val={len(va)}")
print(f"disjoint=True union_equals_accepted=True rejected_excluded=True deterministic_rule=True")
print(f"row_keys={sorted(set().union(*(r.keys() for r, _ in acc.values())))}")
print(f"mask_sha256={mask_prep} vocab_size={mask.get('vocab_size')} suppress_count={len(mask.get('suppress_token_ids', []))}")
