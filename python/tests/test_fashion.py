import numpy as np
import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from fashion.adapters.api.app import create_app
from fashion.config import Settings
from fashion.recommend.catalog import CATALOG
from fashion.recommend.color import delta_e, hex_to_lab, hue_angle, suitability
from fashion.recommend.engine import Recommender, Request
from fashion.vision.skin_tone import estimate, srgb_to_lab

TOKEN = "r" * 40
LIGHT_SKIN = (233, 196, 170)
DARK_SKIN = (120, 72, 50)


def test_lab_reference_values() -> None:
    assert np.allclose(srgb_to_lab(np.array([255, 255, 255])), [100, 0, 0], atol=0.5)
    assert np.allclose(srgb_to_lab(np.array([0, 0, 0])), [0, 0, 0], atol=0.5)
    assert delta_e(hex_to_lab("#FF0000"), hex_to_lab("#FF0000")) == 0.0
    assert 0 <= hue_angle("#1B7F79") < 360
    with pytest.raises(ValueError):
        hex_to_lab("#FFF")


def test_ita_orders_skin_tones() -> None:
    light = estimate(np.tile(LIGHT_SKIN, (50, 1)))
    dark = estimate(np.tile(DARK_SKIN, (50, 1)))
    assert light.ita > dark.ita
    assert light.group in {"light", "very_light", "intermediate"}
    assert dark.group in {"tan", "brown", "dark"}


def test_non_skin_pixels_rejected() -> None:
    with pytest.raises(ValueError, match="skin"):
        estimate(np.tile((0, 0, 255), (50, 1)))
    with pytest.raises(ValueError):
        estimate(np.array([[300, 0, 0]]))


def test_palette_rules() -> None:
    assert suitability("orange", "#E8772E", "warm", 60) > suitability(
        "orange", "#E8772E", "cool", 60
    )


def test_recommender_respects_rules_and_diversity() -> None:
    req = Request(
        undertone="warm",
        skin_lightness=55,
        occasion="festive",
        budget=4_000,
        liked_ids=("SKU001",),
        k=6,
    )
    recs = Recommender().recommend(req)
    assert len(recs) == 6
    assert all(r.item.price <= 4_000 and r.item.in_stock for r in recs)
    assert "SKU001" not in {r.item.item_id for r in recs}
    categories = [r.item.category for r in recs]
    assert max(categories.count(c) for c in categories) <= 2
    assert all(r.why for r in recs)
    assert any(not i.in_stock for i in CATALOG)


def test_api() -> None:
    client = TestClient(create_app(Settings(environment="test", service_token=SecretStr(TOKEN))))
    h = {"X-Service-Token": TOKEN}
    tone = client.post("/v1/skin-tone", json={"pixels": [list(DARK_SKIN)] * 20}, headers=h).json()
    assert tone["undertone"] in {"warm", "cool", "neutral"}
    recs = client.post(
        "/v1/recommendations",
        json={
            "undertone": tone["undertone"],
            "skin_lightness": tone["lightness"],
            "occasion": "wedding",
        },
        headers=h,
    )
    assert recs.status_code == 200 and recs.json()
    bad = client.post("/v1/skin-tone", json={"pixels": [[0, 0, 255]] * 20}, headers=h)
    assert bad.status_code == 422
