"""Skin-tone and recommendation endpoints."""

from __future__ import annotations

from typing import Literal

import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from fashion.recommend.engine import Recommender, Request
from fashion.vision.skin_tone import estimate


class PixelsIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pixels: list[tuple[int, int, int]] = Field(min_length=10, max_length=100_000)


class ToneOut(BaseModel):
    ita: float
    group: str
    undertone: str
    lightness: float
    skin_pixel_ratio: float


class RecommendIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    undertone: Literal["warm", "cool", "neutral"]
    skin_lightness: float = Field(ge=0, le=100)
    occasion: Literal["casual", "office", "formal", "festive", "wedding"] | None = None
    budget: float | None = Field(default=None, gt=0)
    liked_ids: list[str] = Field(default_factory=list, max_length=50)
    k: int = Field(default=6, ge=1, le=20)


class ItemOut(BaseModel):
    item_id: str
    name: str
    price: float
    score: float
    why: list[str]


def build_router() -> APIRouter:
    router = APIRouter(prefix="/v1")
    recommender = Recommender()

    @router.post("/skin-tone", response_model=ToneOut)
    def skin_tone(body: PixelsIn) -> ToneOut:
        try:
            tone = estimate(np.array(body.pixels, dtype=float))
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return ToneOut(
            ita=tone.ita,
            group=tone.group,
            undertone=tone.undertone,
            lightness=tone.lab[0],
            skin_pixel_ratio=tone.skin_pixel_ratio,
        )

    @router.post("/recommendations", response_model=list[ItemOut])
    def recommend(body: RecommendIn) -> list[ItemOut]:
        recs = recommender.recommend(
            Request(
                undertone=body.undertone,
                skin_lightness=body.skin_lightness,
                occasion=body.occasion,
                budget=body.budget,
                liked_ids=tuple(body.liked_ids),
                k=body.k,
            )
        )
        return [
            ItemOut(
                item_id=r.item.item_id,
                name=r.item.name,
                price=r.item.price,
                score=r.score,
                why=list(r.why),
            )
            for r in recs
        ]

    return router
