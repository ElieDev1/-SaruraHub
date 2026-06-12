# SaruraHub REST API

All endpoints are versioned under `/api/v1/`. JSON is the default. Interactive docs:

- Swagger UI: [`/api/docs/`](http://localhost:8000/api/docs/)
- Redoc: [`/api/redoc/`](http://localhost:8000/api/redoc/)
- OpenAPI schema: [`/api/schema/`](http://localhost:8000/api/schema/)

## Authentication

SaruraHub uses **JWT (Bearer)** tokens via `djangorestframework-simplejwt`.

### Obtain tokens

```http
POST /api/v1/auth/token/
Content-Type: application/json

{ "email": "farmer1@sarurahub.rw", "password": "password123" }
```

Response:

```json
{ "access": "eyJ...", "refresh": "eyJ..." }
```

### Refresh

```http
POST /api/v1/auth/token/refresh/
{ "refresh": "eyJ..." }
```

### Verify

```http
POST /api/v1/auth/token/verify/
{ "token": "eyJ..." }
```

### Use

```
Authorization: Bearer <access_token>
```

## Accounts

| Method | Endpoint                          | Description                       | Auth |
| ------ | --------------------------------- | --------------------------------- | ---- |
| POST   | `/api/v1/accounts/register/`      | Register a new user (returns JWT) | No   |
| GET/PATCH | `/api/v1/accounts/me/`         | Authenticated user                | Yes  |
| GET/PATCH | `/api/v1/accounts/profile/`    | Authenticated user's profile      | Yes  |
| GET    | `/api/v1/accounts/users/`         | List users (filter by role)       | Yes  |

## Marketplace

| Method | Endpoint                                          | Description                         |
| ------ | ------------------------------------------------- | ----------------------------------- |
| GET    | `/api/v1/marketplace/categories/`                 | List categories                     |
| GET    | `/api/v1/marketplace/categories/{slug}/`          | Category detail                     |
| GET    | `/api/v1/marketplace/products/`                   | List products (filterable)          |
| POST   | `/api/v1/marketplace/products/`                   | Create product (farmer only)        |
| GET    | `/api/v1/marketplace/products/{slug}/`            | Product detail (increments views)   |
| PATCH/PUT | `/api/v1/marketplace/products/{slug}/`         | Update (owner only)                 |
| DELETE | `/api/v1/marketplace/products/{slug}/`            | Delete (owner only)                 |
| GET    | `/api/v1/marketplace/products/mine/`              | My listings                         |
| GET    | `/api/v1/marketplace/orders/`                     | My orders (as trader or farmer)     |
| POST   | `/api/v1/marketplace/orders/`                     | Place an order (trader only)        |
| POST   | `/api/v1/marketplace/orders/{id}/confirm/`        | Confirm (farmer only)               |
| POST   | `/api/v1/marketplace/orders/{id}/cancel/`         | Cancel                              |
| GET/POST | `/api/v1/marketplace/inquiries/`                | List / create inquiries             |

### Filters & search (products)

- `?category=<id>` `?availability=available` `?location_district=Kigali` `?is_organic=true` `?is_featured=true`
- `?search=tomato` `?ordering=price` / `?ordering=-created_at`

## Training

| Method | Endpoint                                       | Description                                 |
| ------ | ---------------------------------------------- | ------------------------------------------- |
| GET    | `/api/v1/training/categories/`                 | List course categories                      |
| GET    | `/api/v1/training/articles/`                   | List articles (only published unless admin) |
| POST   | `/api/v1/training/articles/`                   | Create article (admin role)                 |
| GET    | `/api/v1/training/articles/{slug}/`            | Article detail                              |
| GET/POST | `/api/v1/training/comments/`                 | List / post comments                        |

Filters: `?category=<id>` `?content_type=video` `?level=beginner` `?is_published=true`

## Weather

| Method | Endpoint                                | Description                                     |
| ------ | --------------------------------------- | ----------------------------------------------- |
| GET    | `/api/v1/weather/locations/`            | Saved locations                                 |
| GET    | `/api/v1/weather/current/?lat=&lon=`    | Current weather + farming recommendation        |
| GET    | `/api/v1/weather/forecast/?lat=&lon=`   | 7-day forecast (aggregated from OpenWeatherMap) |
| GET    | `/api/v1/weather/recommendations/`      | All farming recommendations by condition        |
| GET/POST | `/api/v1/weather/alerts/`             | Weather alerts (POST = admin only)              |

Defaults: `lat=-1.9536, lon=30.0606` (Kigali).

## Messaging

| Method | Endpoint                                       | Description                |
| ------ | ---------------------------------------------- | -------------------------- |
| GET    | `/api/v1/messaging/conversations/`             | My conversations           |
| POST   | `/api/v1/messaging/conversations/`             | Create a conversation      |
| GET    | `/api/v1/messaging/conversations/{id}/messages/` | List messages + mark read |
| GET/POST | `/api/v1/messaging/messages/`                | Messages (across all my conversations) |

## Notifications

| Method | Endpoint                                       | Description                |
| ------ | ---------------------------------------------- | -------------------------- |
| GET    | `/api/v1/notifications/`                       | My notifications           |
| POST   | `/api/v1/notifications/mark_all_read/`         | Mark all as read           |
| POST   | `/api/v1/notifications/{id}/mark_read/`        | Mark one as read           |

## Subscriptions

| Method | Endpoint                                       | Description                |
| ------ | ---------------------------------------------- | -------------------------- |
| GET    | `/api/v1/subscriptions/plans/`                 | Available plans            |
| GET    | `/api/v1/subscriptions/subscriptions/`         | My subscriptions           |
| POST   | `/api/v1/subscriptions/subscriptions/`         | Subscribe to a plan        |

## Errors

| Code | Meaning                  |
| ---- | ------------------------ |
| 400  | Validation failure       |
| 401  | Missing / invalid token  |
| 403  | Permission denied        |
| 404  | Not found                |
| 429  | Throttled (if enabled)   |

Errors are returned as JSON:

```json
{ "detail": "Authentication credentials were not provided." }
```

## Pagination

Default page size is 20. Responses include:

```json
{
  "count": 137,
  "next": "http://.../api/v1/marketplace/products/?page=3",
  "previous": "http://.../api/v1/marketplace/products/?page=1",
  "results": [ /* ... */ ]
}
```

Use `?page=N` and (where applicable) `?page_size=N`.
