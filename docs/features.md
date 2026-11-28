# Features and API

## What's implemented

- **Skin-tone estimation** (`vision/skin_tone.py`): YCbCr skin-pixel segmentation, then sRGB to CIELAB (D65) conversion, then the **Individual Typology Angle** (ITA), a dermatology standard, into six tone groups, plus undertone (warm, cool or neutral) from the Lab hue angle. Photos are processed in memory and never stored
- **Colour science for recommendations** (`recommend/color.py`): hex to Lab, CIE76 colour difference, hue families, and seasonal-palette rules per tone and undertone, with contrast against skin lightness
- **Two-stage recommender** (`recommend/engine.py`):
  1. **Retrieval**: cosine similarity between item embeddings (category, occasion, tags and Lab colour) and the shopper's profile, built from liked items
  2. **Ranking**: weighted colour suitability, occasion match and preference similarity, with an explanation for every item
  3. **Business rules**: in stock, within budget and a maximum per category, followed by **MMR diversity re-ranking**
- **Demo catalogue** of 40 items (`recommend/catalog.py`)
- **Java experiment assignment**: deterministic, sticky A/B bucketing via hashing, so every shopper always sees the same ranking variant, plus server-side business rules

## API

| Method | Path | Service | Purpose |
| --- | --- | --- | --- |
| POST | `/v1/skin-tone` | Python | Tone group, ITA, undertone from skin pixels (RGB) |
| POST | `/v1/recommendations` | Python | Ranked, explained outfit recommendations |
| GET | `/api/v1/experiments/{experiment}/arm` | Java | Sticky A/B arm for the signed-in shopper |
