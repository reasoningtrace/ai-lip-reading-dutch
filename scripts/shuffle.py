"""Check. Does an answer fit its own clip better than a random other clip?

Usage: python scripts/shuffle.py [--aligned]
Shuffles the clips 20,000 times and counts how often the hits are then at least as high (p).
Four conditions, twice each (whole words, and only the first six letters): eight tests in total.
"""
import json
import os
import random
import sys

from score import ROOT, content_overlap, norm

FIELD = "truth_aligned" if "--aligned" in sys.argv else "truth"
clips = {c["id"]: norm(c[FIELD]) for c in json.load(open(os.path.join(ROOT, "data", "clips.json"), encoding="utf-8"))}
ids = list(clips)


def hits(ref, hyp, stem):
    if not stem:
        return content_overlap(ref, hyp)[0]
    from collections import Counter
    from score import STOP
    a, b = (Counter(w[:6] for w in x if w not in STOP) for x in (ref, hyp))
    return sum((a & b).values())


random.seed(1)
for stem in (False, True):
    print("first six letters" if stem else "whole words")
    for cond in ("C0_guess", "C1_context", "C1_forced", "C2_blind"):
        out = {i: norm(json.load(open(os.path.join(ROOT, "runs", cond, i + ".json"), encoding="utf-8"))["transcript"]) for i in ids}
        m = {(i, j): hits(clips[j], out[i], stem) for i in ids for j in ids}
        own = sum(m[i, i] for i in ids)
        other = sum(v for (i, j), v in m.items() if i != j) / (len(ids) - 1)
        ge = 0
        for _ in range(20000):
            p = ids[:]
            random.shuffle(p)
            ge += sum(m[i, p[k]] for k, i in enumerate(ids)) >= own
        print(f"  {cond:11} own clip {own:2d}  other clips on average {other:4.1f}  p = {ge / 20000:.3f}")
