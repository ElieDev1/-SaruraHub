# SaruraHub

> Modern agricultural platform connecting Rwandan farmers and traders.

SaruraHub is a Django 5 + Django REST Framework application that brings together a marketplace,
training center, weather intelligence, messaging, and subscription plans for farmers, traders,
and agricultural extension officers in Rwanda.

## Features

- **Marketplace** — Farmers list products (crops, livestock, dairy, fruits, vegetables, poultry, fish).
  Traders browse, search by category/district, send inquiries, and place orders.
- **Training Center** — Articles, videos, and step-by-step tutorials organized by category and level.
- **Weather Center** — OpenWeatherMap integration with current conditions, 7-day forecast, farming
  recommendations, and severity-tagged weather alerts.
- **Messaging** — Direct conversations between any two users, plus product inquiries.
- **Notifications** — In-app notifications for orders, messages, inquiries, weather alerts, and new training.
- **Subscription plans** — Free, Basic, Premium tiers with progressive limits and perks.
- **Role-based dashboards** — Tailored views for Farmer, Trader, Admin, and Extension Officer.
- **REST API** — Full DRF API with JWT auth and OpenAPI (Swagger / Redoc) docs at `/api/docs/`.

## Tech Stack

- **Backend:** Django 5, Django REST Framework, SimpleJWT
- **Database:** MySQL (production) / SQLite (development fallback)
- **Frontend:** Bootstrap 5 + Bootstrap Icons, responsive templates, crispy-forms
- **API docs:** drf-spectacular (Swagger UI + Redoc)
- **Weather:** OpenWeatherMap API (with mock fallback when no key configured)
- **Other:** whitenoise (static serving), django-cors-headers, django-filter

## Quick Start

```bash
# 1. Clone
git clone https://github.com/ElieDev1/-SaruraHub.git
cd -SaruraHub

# 2. Virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Dependencies
pip install -r requirements.txt

# 4. Environment
cp .env.example .env
# Edit .env — at minimum, set USE_SQLITE=True for dev, or configure MySQL credentials.

# 5. Database
python manage.py migrate

# 6. Seed sample data (creates demo users, products, training articles, weather data)
python manage.py seed_sarurahub

# 7. Create superuser (optional — `admin / password123` already exists from seed)
python manage.py createsuperuser

# 8. Run
python manage.py runserver
```

Open http://127.0.0.1:8000 — the homepage shows featured products, current weather,
categories, and the latest articles. Log in with one of the demo accounts below.

## Demo Accounts

| Role               | Username   | Password      |
| ------------------ | ---------- | ------------- |
| Admin              | `admin`    | `password123` |
| Farmer             | `farmer1`  | `password123` |
| Farmer             | `farmer2`  | `password123` |
| Trader             | `trader1`  | `password123` |
| Trader             | `trader2`  | `password123` |
| Extension Officer  | `officer1` | `password123` |

## URLs

| URL                      | Purpose                                     |
| ------------------------ | ------------------------------------------- |
| `/`                      | Landing page                                |
| `/marketplace/`          | Browse products                             |
| `/training/`             | Browse training articles & videos           |
| `/weather/`              | Weather Center (current + 7-day + alerts)   |
| `/subscriptions/`        | Pricing plans                               |
| `/messaging/`            | Inbox (auth)                                |
| `/notifications/`        | Notifications list (auth)                   |
| `/accounts/login/`       | Login                                       |
| `/accounts/signup/`      | Sign up                                     |
| `/dashboard/`            | Role-specific dashboard (auth)              |
| `/admin/`                | Django admin                                |
| `/api/v1/...`            | REST API (see `docs/API.md` and `/api/docs/`) |
| `/api/docs/`             | Swagger UI                                  |
| `/api/redoc/`            | Redoc                                       |

## Configuration

All settings are read from environment variables via `python-decouple`. See `.env.example`.

| Variable                 | Description                                              |
| ------------------------ | -------------------------------------------------------- |
| `SECRET_KEY`             | Django secret key                                        |
| `DEBUG`                  | `True` or `False`                                        |
| `ALLOWED_HOSTS`          | Comma-separated                                          |
| `USE_SQLITE`             | `True` to use SQLite locally; `False` to use MySQL       |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | MySQL credentials                  |
| `OPENWEATHER_API_KEY`    | Get one at https://openweathermap.org/api                |
| `JWT_ACCESS_LIFETIME_MIN`| Access token lifetime in minutes                         |
| `JWT_REFRESH_LIFETIME_DAYS` | Refresh token lifetime in days                        |

If `OPENWEATHER_API_KEY` is not set, the Weather Center returns realistic mock data so the rest of the
platform remains usable in development.

## Project Structure

```
sarurahub/
├── apps/
│   ├── accounts/        # Custom User, Profile, JWT auth, signup/login
│   ├── marketplace/     # Categories, products, orders, inquiries
│   ├── training/        # Course categories, articles, videos, comments
│   ├── weather/         # OpenWeatherMap integration, alerts, recommendations
│   ├── messaging/       # Conversations + messages
│   ├── notifications/   # In-app notifications with auto-signals
│   ├── subscriptions/   # Plans + user subscriptions
│   └── core/            # Landing, dashboards, context processors, seed command
├── sarurahub/           # Project settings, urls, wsgi, asgi
├── templates/           # Shared HTML templates (Bootstrap 5)
├── static/              # CSS, JS
├── docs/                # ERD + API documentation
└── manage.py
```

## Database

Models follow these relationships (see `docs/ERD.md` for the full diagram):

- `User` → `Profile` (1:1)
- `User (farmer)` → `Product` (1:M); `Product` → `Category` (M:1)
- `Order` ties `Product`, `Farmer`, `Trader`
- `Article` → `CourseCategory` (M:1); `Article` → `ArticleComment` (1:M)
- `Conversation` ⇄ `User` (M:M via participants); `Message` → `Conversation` (M:1)
- `Notification` → `User` (M:1)
- `Subscription` → `Plan` (M:1), `User` (M:1)
- `WeatherAlert` → `Location` (M:1); `FarmingRecommendation` keyed by weather condition.

## API

The full API is documented interactively at `/api/docs/`. JWT authentication:

```bash
# Obtain tokens
curl -X POST http://localhost:8000/api/v1/auth/token/ \
     -H "Content-Type: application/json" \
     -d '{"email":"farmer1@sarurahub.rw","password":"password123"}'

# Use access token
curl http://localhost:8000/api/v1/marketplace/products/ \
     -H "Authorization: Bearer <access_token>"
```

See [`docs/API.md`](docs/API.md) for an overview of endpoints.

## Roadmap

- [x] Project scaffolding (settings, apps, JWT auth, OpenAPI docs)
- [x] Accounts with roles + profiles
- [x] Marketplace (products, orders, inquiries, categories)
- [x] Training Center (articles, videos, comments)
- [x] Weather Center (OpenWeatherMap integration + recommendations + alerts)
- [x] Messaging + Notifications with signals
- [x] Subscription plans + dashboards
- [x] Sample data seed + admin customization + responsive Bootstrap UI
- [ ] Mobile money payment integration (MTN / Airtel)
- [ ] SMS notifications for premium subscribers (Africa's Talking)
- [ ] Multi-language support (Kinyarwanda, French, English)

## License

MIT
