"""Two-stage recommender: retrieval, ranking, business rules and MMR diversity."""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from fashion.recommend.catalog import CATALOG, Item
from fashion.recommend.color import hex_to_lab, suitability

CATEGORIES = sorted({i.category for i in CATALOG})
OCCASIONS = sorted({o for i in CATALOG for o in i.occasions})


def embed(item: Item) -> np.ndarray:
    cat = [1.0 if item.category == c else 0.0 for c in CATEGORIES]
    occ = [1.0 if o in item.occasions else 0.0 for o in OCCASIONS]
    lab = hex_to_lab(item.hex) / np.array([100.0, 128.0, 128.0])
    vec = np.concatenate([cat, occ, lab])
    return np.asarray(vec / (np.linalg.norm(vec) or 1.0), dtype=float)


EMBEDDINGS = {item.item_id: embed(item) for item in CATALOG}


@dataclass(frozen=True)
class Recommendation:
    item: Item
    score: float
    why: tuple[str, ...]


@dataclass(frozen=True)
class Request:
    undertone: str
    skin_lightness: float
    occasion: str | None = None
    budget: float | None = None
    liked_ids: tuple[str, ...] = ()
    max_per_category: int = 2
    k: int = 6


class Recommender:
    def __init__(self, catalog: Sequence[Item] = CATALOG, diversity: float = 0.3) -> None:
        self.catalog = list(catalog)
        self.diversity = diversity

    def _profile(self, liked: Sequence[str]) -> np.ndarray | None:
        vectors = [EMBEDDINGS[i] for i in liked if i in EMBEDDINGS]
        if not vectors:
            return None
        mean = np.mean(vectors, axis=0)
        return np.asarray(mean / (np.linalg.norm(mean) or 1.0), dtype=float)

    def recommend(self, req: Request) -> list[Recommendation]:
        profile = self._profile(req.liked_ids)
        scored: list[Recommendation] = []
        for item in self.catalog:
            # business rules first: never recommend what cannot be bought
            if not item.in_stock or item.item_id in req.liked_ids:
                continue
            if req.budget is not None and item.price > req.budget:
                continue
            color = suitability(item.family, item.hex, req.undertone, req.skin_lightness)
            occasion = 1.0 if req.occasion is None or req.occasion in item.occasions else 0.0
            pref = float(EMBEDDINGS[item.item_id] @ profile) if profile is not None else 0.5
            score = 0.5 * color + 0.3 * occasion + 0.2 * pref
            why = [
                f"{item.family} suits a {req.undertone} undertone"
                if color >= 0.6
                else f"{item.family} is a neutral choice"
            ]
            if req.occasion and occasion:
                why.append(f"made for {req.occasion}")
            if profile is not None and pref > 0.8:
                why.append("similar to items you liked")
            scored.append(Recommendation(item, round(score, 4), tuple(why)))
        return self._diversify(scored, req)

    def _diversify(self, candidates: list[Recommendation], req: Request) -> list[Recommendation]:
        """Maximal Marginal Relevance with a per-category cap."""
        chosen: list[Recommendation] = []
        per_category: Counter[str] = Counter()
        pool = sorted(candidates, key=lambda r: r.score, reverse=True)
        while pool and len(chosen) < req.k:

            def mmr(r: Recommendation) -> float:
                if not chosen:
                    return r.score
                sim = max(
                    float(EMBEDDINGS[r.item.item_id] @ EMBEDDINGS[c.item.item_id]) for c in chosen
                )
                return (1 - self.diversity) * r.score - self.diversity * sim

            best = max(pool, key=mmr)
            pool.remove(best)
            if per_category[best.item.category] >= req.max_per_category:
                continue
            per_category[best.item.category] += 1
            chosen.append(best)
        return chosen
