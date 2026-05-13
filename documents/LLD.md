# Low-Level Design (LLD) & Architecture

## 1. Database Schema Design

```mermaid
erDiagram
    User ||--o{ URL : "creates (optional)"
    URL ||--o{ Analytics : "tracks"

    User {
        int user_id PK
        string username UK
        string email UK
        string password
        int click_sum "Denormalized for O(1) Reads"
        datetime created_at
        datetime updated_at
    }

    URL {
        string short_key PK
        text root_url
        int user_id FK "Nullable"
        datetime created_at
    }

    Analytics {
        int id PK
        string short_key FK
        int click_count
        datetime created_at
    }
```

### `User` Table (Custom Auth Model)
- `user_id` (PK, AutoField)
- `username` (Varchar, Unique)
- `email` (Varchar, Unique)
- `password` (Varchar, Hashed)
- `click_sum` (Integer, Default: 0) - *Denormalized field for O(1) dashboard analytics reads.*
- `created_at`, `updated_at`

### `URL` Table
- `short_key` (PK, Varchar, max_length=15)
- `root_url` (Text)
- `created_at` (DateTime)
- `user_id` (FK -> User, Nullable)

### `analtyics` Table
- `id` (PK, AutoField)
- `url_id` (FK -> URL)
- `click_count` (Integer, Default: 0)
- `created_at` (DateTime, auto_now_add)

## 2. Low-Level Optimizations

### 2.1 Concurrency & Race Condition Mitigation
When multiple users click a link simultaneously, standard `click_count += 1` logic results in lost data due to race conditions. 
**Solution:** The system utilizes PostgreSQL row-level locking via Django `F()` expressions.
```python
analytics_obj.click_count = F('click_count') + 1
analytics_obj.save(update_fields=['click_count'])
```

### 2.2 O(1) Redirection Complexity
To prevent database bottlenecks during read-heavy operations, URL mappings are stored in a Redis HashMap.
**Implementation:** `redis_client.hget("urls", short_key)` is executed before touching PostgreSQL.

### 2.3 Eliminating N+1 Queries
Dashboard analytics previously looped through URLs to sum clicks, resulting in O(N) database queries.
**Solution:** The dashboard utilizes Django's `annotate(Sum('click_count'))` for individual URL metrics, and relies on the denormalized `user.click_sum` field for global user metrics, reducing the dashboard load to a single `O(1)` query.

## 3. Caching Strategy (Cache-Aside)
- **Read**: Check Redis -> If Miss, fetch from Postgres -> Write to Redis.
- **Write**: Insert to Postgres -> Update Redis.
- **Delete**: Remove from Postgres -> `hdel` from Redis.
