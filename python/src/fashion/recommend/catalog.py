"""Demo catalogue (40 items)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    item_id: str
    name: str
    category: str
    family: str
    hex: str
    price: float
    occasions: tuple[str, ...]
    in_stock: bool = True


_RAW = [
    ("kurta", "red", "#B22222", 3500, ("festive", "wedding")),
    ("kurta", "navy", "#1F2A44", 3200, ("formal", "casual")),
    ("kurta", "cream", "#F3E5C8", 2900, ("casual", "festive")),
    ("kurta", "emerald", "#046307", 4100, ("wedding", "festive")),
    ("kurta", "pink", "#E75480", 3300, ("festive",)),
    ("shirt", "white", "#F8F8F8", 2500, ("formal", "office")),
    ("shirt", "blue", "#4A78C2", 2400, ("office", "casual")),
    ("shirt", "olive", "#708238", 2600, ("casual",)),
    ("shirt", "grey", "#8C8C8C", 2300, ("office",)),
    ("shirt", "teal", "#1B7F79", 2700, ("casual", "office")),
    ("dupatta", "orange", "#E8772E", 1800, ("festive", "wedding")),
    ("dupatta", "purple", "#6A3D9A", 1900, ("wedding",)),
    ("dupatta", "yellow", "#E1B400", 1700, ("festive",)),
    ("dupatta", "teal", "#1B7F79", 1750, ("casual",)),
    ("dupatta", "white", "#FAFAFA", 1500, ("formal",)),
    ("trousers", "brown", "#6B4423", 2800, ("casual", "office")),
    ("trousers", "navy", "#1F2A44", 3000, ("office", "formal")),
    ("trousers", "grey", "#7A7A7A", 2700, ("office",)),
    ("trousers", "cream", "#EDE0C8", 2600, ("casual",)),
    ("trousers", "olive", "#5B6B2F", 2750, ("casual",)),
    ("waistcoat", "red", "#8B1A1A", 5200, ("wedding",)),
    ("waistcoat", "navy", "#1C2541", 5000, ("wedding", "formal")),
    ("waistcoat", "emerald", "#0B6623", 5400, ("wedding", "festive")),
    ("waistcoat", "brown", "#5C3A21", 4800, ("formal",)),
    ("waistcoat", "grey", "#606060", 4500, ("formal", "office")),
    ("shawl", "orange", "#C8611D", 4200, ("festive",)),
    ("shawl", "blue", "#2E5EAA", 4000, ("casual",)),
    ("shawl", "purple", "#5B2C83", 4300, ("wedding",)),
    ("shawl", "brown", "#7B5233", 3900, ("casual",)),
    ("shawl", "pink", "#D9668F", 4100, ("festive",)),
    ("sweater", "teal", "#167D7F", 3600, ("casual",)),
    ("sweater", "yellow", "#D4A017", 3400, ("casual",)),
    ("sweater", "grey", "#999999", 3300, ("office", "casual")),
    ("sweater", "red", "#A52A2A", 3500, ("casual",)),
    ("sweater", "navy", "#202A44", 3700, ("office",)),
    ("scarf", "emerald", "#0A7E4A", 1200, ("casual", "formal")),
    ("scarf", "cream", "#F0E6D2", 1100, ("casual",)),
    ("scarf", "blue", "#3366CC", 1150, ("office",)),
    ("scarf", "orange", "#E07B39", 1250, ("festive",)),
    ("scarf", "purple", "#7D3C98", 1300, ("wedding", "festive")),
]

CATALOG: tuple[Item, ...] = tuple(
    Item(
        f"SKU{i:03d}",
        f"{family.title()} {category}",
        category,
        family,
        hex_,
        float(price),
        occasions,
        in_stock=(i % 13 != 7),
    )
    for i, (category, family, hex_, price, occasions) in enumerate(_RAW, start=1)
)
