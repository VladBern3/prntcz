"""Offline retrieval eval: compare embedding models and calibrate the relevance threshold.

    uv run python -m app.ai.rag.evaluate                       # configured EMBED_MODEL
    uv run python -m app.ai.rag.evaluate --model a --model b   # compare models

Runs in memory (no Qdrant, no API calls). Downloads each fastembed model once into
EMBED_CACHE_DIR. Metrics: hit@1, hit@k (any expected chunk in top-k), MRR, and the top-1
score of answerable vs. unanswerable questions; the threshold should sit between them.
"""

import argparse
import json
import math
import sys
import time
from pathlib import Path

from app.ai.rag.documents import load_directory
from app.ai.rag.embeddings import Embedder, FastEmbedder, HashEmbedder
from app.core.config import get_settings

CASES = Path(__file__).resolve().parents[4] / "evals" / "cases" / "retrieval_m3.json"


def _cos(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    return dot / ((math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))) or 1.0)


def evaluate(embedder: Embedder, k: int, cases_path: Path = CASES, verbose: bool = False) -> dict:
    s = get_settings()
    chunks = load_directory(Path(s.knowledge_dir))
    cases = json.loads(cases_path.read_text(encoding="utf-8"))["cases"]
    t0 = time.perf_counter()
    doc_vecs = embedder.embed_documents([c.embed_text for c in chunks])
    index_s = time.perf_counter() - t0

    hit1 = hitk = 0
    rr = 0.0
    pos_top: list[float] = []  # top-1 score, answerable questions
    neg_top: list[float] = []  # top-1 score, unanswerable questions
    misses: list[str] = []
    answerable = [c for c in cases if c["expected"]]
    t0 = time.perf_counter()
    for case in cases:
        q = embedder.embed_query(case["q"])
        ranked = sorted(
            ((_cos(q, v), c.chunk_id) for v, c in zip(doc_vecs, chunks, strict=True)),
            reverse=True,
        )
        top = ranked[0][0]
        if not case["expected"]:
            neg_top.append(top)
            continue
        pos_top.append(top)
        ids = [cid for _, cid in ranked]
        rank = min((ids.index(e) + 1 for e in case["expected"] if e in ids), default=None)
        if rank == 1:
            hit1 += 1
        if rank and rank <= k:
            hitk += 1
            rr += 1 / rank
        else:
            misses.append(f"  miss [{case['lang']}] {case['q']} -> {ids[0]} ({top:.3f})")
        if verbose:
            print(f"  {rank or '-':>3} {top:.3f} [{case['lang']}] {case['q']}")
    query_ms = (time.perf_counter() - t0) * 1000 / len(cases)

    n = len(answerable)
    return {
        "model": embedder.name,
        "dim": embedder.dim,
        "hit@1": hit1 / n,
        f"hit@{k}": hitk / n,
        "mrr": rr / n,
        "answerable_top1_min": min(pos_top),
        "answerable_top1_p10": sorted(pos_top)[max(0, len(pos_top) // 10 - 1)],
        "unanswerable_top1_max": max(neg_top) if neg_top else None,
        "index_s": round(index_s, 2),
        "query_ms": round(query_ms, 1),
        "misses": misses,
    }


def main(argv: list[str] | None = None) -> int:
    s = get_settings()
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--model", action="append", help="fastembed model (repeatable)")
    p.add_argument("-k", type=int, default=s.rag_top_k)
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args(argv)

    for name in args.model or [s.embed_model]:
        t0 = time.perf_counter()
        embedder = (
            HashEmbedder() if name == HashEmbedder.name else FastEmbedder(name, s.embed_cache_dir)
        )
        load_s = time.perf_counter() - t0
        r = evaluate(embedder, args.k, verbose=args.verbose)
        print(
            f"\n== {r['model']} (dim {r['dim']}, load {load_s:.1f}s, index {r['index_s']}s, "
            f"{r['query_ms']} ms/query)"
        )
        print(
            f"   hit@1 {r['hit@1']:.2f}  hit@{args.k} {r[f'hit@{args.k}']:.2f}  MRR {r['mrr']:.2f}"
        )
        neg = r["unanswerable_top1_max"]
        print(
            f"   top-1 score: answerable min {r['answerable_top1_min']:.3f} "
            f"(p10 {r['answerable_top1_p10']:.3f}), off-topic max "
            f"{neg:.3f}"
            if neg is not None
            else ""
        )
        for m in r["misses"]:
            print(m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
