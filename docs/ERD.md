# SaruraHub — Entity Relationship Diagram

A high-level view of the SaruraHub data model. Boxes are tables; arrows point from
the foreign-key side to the referenced (PK) side.

## Diagram (ASCII)

```
+--------------------+        +---------------------+
|       User         | 1----1 |      Profile        |
|--------------------|        |---------------------|
| PK id              |        | PK id               |
| email (unique)     |        | FK user_id          |
| username           |        | district, sector    |
| role               |        | farm_size_hectares  |
| phone_number       |        | business_name       |
| is_verified        |        | bio, website        |
+----+----+----+-----+        +---------------------+
     |    |    |
     |    |    |  1
     |    |    +-------------------------+
     |    |                              |
     |    | 1                            v
     |    +-----------+        +--------------------+
     |                |        |    Notification    |
     |                |        |--------------------|
     |                | M:1    | FK recipient_id    |
     |                |  M-----| kind, title, body  |
     |                |        | is_read, link      |
     |                |        +--------------------+
     | 1
     v M
+--------------------+ M:1   +--------------------+
|     Product        |-------|      Category      |
|--------------------|       |--------------------|
| FK farmer_id (User)|       | PK id              |
| FK category_id     |       | name (unique)      |
| title, slug        |       | kind, slug         |
| price, unit        |       | parent (self FK)   |
| availability       |       +--------------------+
| location_district  |
| main_image         |
+----+----+----+-----+
     |    |    |
     | 1  | 1  | 1
     v M  v M  v M
+--------+ +--------+ +-----------------+
| Image  | | Order  | | Inquiry         |
|--------| |--------| |-----------------|
| FK     | | FK     | | FK product_id   |
| image  | | trader | | FK trader_id    |
+--------+ | farmer | | message         |
           | qty    | | is_resolved     |
           | status | +-----------------+
           +--------+

+------------------+  M:1   +-------------------+
|     Article      |--------|  CourseCategory   |
|------------------|        |-------------------|
| FK category_id   |        | name, slug, kind  |
| FK author_id     |        +-------------------+
| title, content   |
| content_type     |        +-------------------+
| level            |   1    |  ArticleComment   |
| is_published     |--------|-------------------|
| views_count      |   M    | FK article_id     |
+------------------+        | FK user_id        |
                            | body              |
                            +-------------------+

+----------------------+ 1   M +------------------+
|    Conversation      |-------|     Message      |
|----------------------|       |------------------|
| participants (M2M)   |       | FK conversation  |
| subject              |       | FK sender (User) |
| FK related_product?  |       | body, attachment |
+----------------------+       | is_read          |
                               +------------------+

+-----------------+
|   Location      |
|-----------------|
| name, district  |
| lat, lon        |
| is_default      |
+--------+--------+
         | 1
         v M
+--------------------+
|   WeatherAlert     |
|--------------------|
| FK location_id     |
| severity, title    |
| starts_at, ends_at |
+--------------------+

+--------------------------+
| FarmingRecommendation    |
|--------------------------|
| condition (unique)       |
| title, advice            |
| crops_advice             |
| livestock_advice         |
+--------------------------+

+-------------+  M:1  +-----------------+
| Subscription|-------|      Plan       |
|-------------|       |-----------------|
| FK user_id  |       | tier (unique)   |
| FK plan_id  |       | name, prices    |
| status      |       | max_listings    |
| started_at  |       | feature flags   |
| expires_at  |       +-----------------+
+-------------+
```

## Detailed Relationships

### Accounts

- **User (1) — (1) Profile** — `Profile` is auto-created via a `post_save` signal on every new User.
- **User.role** ∈ `{admin, farmer, trader, extension_officer}`.

### Marketplace

- **User (farmer) (1) — (M) Product** — Only users with `role=farmer` create listings.
- **Category (1) — (M) Product** — Categories: Crops, Livestock, Dairy, Fruits, Vegetables, Poultry, Fish, Other.
- **Category (1) — (M) Category** — Self-referential `parent` enables subcategories.
- **Product (1) — (M) ProductImage** — Additional gallery images.
- **Order** ties three FKs: `trader` (User), `farmer` (User), `product` (Product). `total_price` is derived in `save()`.
- **Product (1) — (M) Inquiry** — A trader inquiry about a product.

### Training

- **CourseCategory (1) — (M) Article** — Categories: Agronomy, Livestock Care, Agri-business, Climate-smart Farming.
- **User (extension_officer or admin) (1) — (M) Article** as author.
- **Article (1) — (M) ArticleComment**.
- Articles support `content_type` ∈ `{article, video, tutorial}` and `level` ∈ `{beginner, intermediate, advanced}`.

### Weather

- **Location (1) — (M) WeatherAlert** — Alerts are scoped to a location.
- **FarmingRecommendation** is keyed by weather condition (`sunny`, `cloudy`, `rainy`, `stormy`, `hot`, `cold`, `dry`, `wet`)
  and looked up by the weather service to attach advice to the current forecast.

### Messaging

- **Conversation (M) — (M) User** via the `participants` M2M field.
- **Conversation (1) — (M) Message**.
- An optional `related_product` FK lets conversations be anchored to a marketplace listing.

### Notifications

- **User (1) — (M) Notification** — Created automatically by signals:
  - `Order` save → notify farmer (on creation) and trader (on updates).
  - `Inquiry` create → notify product's farmer.
  - `Message` create → notify the other conversation participants.
  - `WeatherAlert` create → notify users whose profile district matches.
  - `Article` first publish → notify farmers and extension officers.

### Subscriptions

- **Plan** has 3 tiers (`free`, `basic`, `premium`) with progressive perks.
- **User (1) — (M) Subscription** — A user can have multiple historical subscriptions; the
  `is_active` property checks `status` + `expires_at`.

## Indexes

Defined explicitly in models:

| Table                | Index                                       |
| -------------------- | ------------------------------------------- |
| `marketplace_product`| `(category, availability)`, `(location_district)` |
| `training_article`   | `(category, is_published)`, `(content_type)` |
| `notifications_notification` | `(recipient, is_read)`              |
