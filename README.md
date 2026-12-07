# Umuhinzi Market

> Project #67 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A direct farmer-to-buyer marketplace: farmer profiles, produce listings, stock-aware orders and a simple order history.

## Features

- Farmer directory with district and phone
- Produce listings with price, unit and available quantity
- Buyers place orders that decrement produce stock
- Order totals are calculated server-side
- Farmers and produce are managed from the dashboard

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/farmers/` | List Farmers |
| GET/POST | `/t/farmers/new` | Create Farmer |
| GET/POST | `/t/farmers/<id>/edit` | Edit Farmer |
| POST | `/t/farmers/<id>/delete` | Delete Farmer |
| GET | `/t/produce/` | List Produce |
| GET/POST | `/t/produce/new` | Create Produce |
| GET/POST | `/t/produce/<id>/edit` | Edit Produce |
| POST | `/t/produce/<id>/delete` | Delete Produce |
| GET | `/t/orders/` | List Orders |
| GET/POST | `/t/orders/new` | Create Order |
| GET/POST | `/t/orders/<id>/edit` | Edit Order |
| POST | `/t/orders/<id>/delete` | Delete Order |
| GET | `/market` | Produce marketplace |
| POST | `/order/<id>` | Place order |
| GET | `/farmers/<id>` | Farmer profile |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

`/order/<produce_id>` validates the requested quantity against the listing, computes `price * qty`, decrements stock and writes the order. The marketplace page shows the updated quantity immediately.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/farmer-marketplace)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t farmer-marketplace .
docker run -p 8000:8000 -e PORT=8000 farmer-marketplace
```
