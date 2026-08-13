# ResaleAI AI-only FastAPI service

This project implements only the AI actions designed in `resaleai_console_99.html`:

1. garment vision and attribute extraction;
2. multilingual description and SEO generation;
3. source-image-based product-shot generation;
4. background removal;
5. optional calibrated garment measurement adapter;
6. MongoDB AI job/result records.

It intentionally does not implement users, products CRUD, Shopify export, authentication,
billing, or other application backend features.

## 1. Requirements

- Python 3.11+
- MongoDB local or Atlas
- Anthropic API key
- fal.ai API key
- Optional local Size AI service

## 2. Install

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
cp .env.example .env
```

On Windows, copy `.env.example` to `.env` manually.

## 3. Configure `.env`

```env
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=resale_ai
ANTHROPIC_API_KEY=...
FAL_KEY=...
```

Do not place provider keys in the HTML or browser JavaScript.

## 4. Run

```bash
uvicorn app.main:app --reload --port 8000
```

Open API docs:

```text
http://localhost:8000/docs
```

## 5. Endpoints

### POST `/api/ai/vision/attributes`

Multipart fields:

- `files`: one or more source images;
- `taxonomy_candidates_json`: JSON array;
- `product_id`: optional.

Example taxonomy candidate:

```json
[
  {
    "id": "aa-1-13-23",
    "name": "Clothing > Sweaters",
    "allowed_attributes": {
      "neckline": ["Crew", "V-neck", "Mock"],
      "fabric": ["Wool", "Cotton", "Acrylic"],
      "pattern": ["Solid", "Striped", "Floral"]
    }
  }
]
```

### POST `/api/ai/copy/generate`

```json
{
  "product_id": "BL-1001",
  "languages": ["pl", "en"],
  "source": {
    "brand": "Zara",
    "size": "M",
    "composition": "80% wool, 20% polyamide",
    "fit": "Regular",
    "color": "Sage green",
    "condition": "Very good — light wear",
    "care": "30°C, do not bleach",
    "defects": ["Small mark at hem (1 cm)"],
    "category": "Sweaters",
    "taxonomy_attributes": {
      "fabric": "Wool",
      "pattern": "Solid"
    }
  }
}
```

### POST `/api/ai/images/generate`

Multipart fields:

- `file`;
- `shot_name`;
- `model`;
- `prompt`;
- `image_size`;
- `output_format`;
- `product_id`: optional.

Supported UI model values:

- `fal-ai/flux-2/pro`
- `fal-ai/bytedance/seedream-5-lite`
- `fal-ai/nano-banana-2`
- `bg`

The backend maps the HTML values to current provider endpoints.

### POST `/api/ai/measurements/generate`

This route is an adapter, not a guessed measurement model. The HTML supplies a Size AI
base URL, key, and station ID but no API specification. The included adapter assumes:

```text
POST {SIZE_AI_BASE_URL}/measure
```

with multipart `images`, `station_id`, and `category`, returning:

```json
{
  "measurements": [
    {
      "key": "chest_width",
      "label_pl": "Szerokość pacha–pacha",
      "label_en": "Pit-to-pit width",
      "value_cm": 49.5,
      "confidence": 0.94
    }
  ],
  "requires_review": false,
  "review_reasons": []
}
```

Modify only `app/providers/size_ai_provider.py` after receiving the real provider contract.
Exact centimetre measurements require a calibrated capture setup, depth/LiDAR, a calibration
mat, or another known physical reference.

## 6. Connect the existing HTML

Use `examples/frontend-ai.js` and replace the current hard-coded handlers:

- `gen-one` / `gen-all` -> `generateShot()`
- `gen-attrs` -> `generateAttributes()`
- `gen-copy` -> `generateCopy()`
- `gen-meas` -> `measureGarment()`
- `regen` -> `generateShot()`

After a successful call, assign `response.data` to the corresponding `photoState` fields and
call the HTML's existing `render()` function.

## 7. Important production note

This starter waits for fal.ai generation by using `fal_client.subscribe()`. For large nightly
batches, replace that call with fal queue submission plus webhook/result handling. The rest of
the service interfaces can remain unchanged.
