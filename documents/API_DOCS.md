# API Documentation

Below is the low-level documentation for the primary endpoints in the ShortenIt application. While the application currently uses Django's MVT pattern (returning HTML templates), the internal routing acts identically to standard API endpoints.

---

### 1. Shorten URL
Generates a short key for a provided long URL.

- **Endpoint:** `/shorten`
- **Method:** `POST`
- **Authentication:** Optional (If authenticated, links are tied to the user's dashboard).
- **Payload (Form Data):**
  - `long_url` (string, required): The destination URL.
- **Behavior:**
  1. Hashes the `long_url` using MD5 and truncates to 7 characters.
  2. Resolves collisions if the hash already exists.
  3. Saves to PostgreSQL.
  4. Caches the `<short_key> : <long_url>` mapping in Redis.

```mermaid
sequenceDiagram
    participant Client
    participant Django
    participant Postgres
    participant Redis

    Client->>Django: POST /shorten {long_url}
    Django->>Django: Hash MD5(long_url)
    Django->>Postgres: Check for collision
    alt Exists
        Django->>Django: Regenerate/Append Hash
    end
    Django->>Postgres: Insert URL
    Django->>Redis: HSET ("urls", short_key, long_url)
    Django-->>Client: 200 OK (Returns short_url)
```

- **Response:** Redirects to `home` with the generated `short_url` in the context.

---

### 2. URL Redirection
Redirects the user to the root URL associated with the short key and logs analytics.

- **Endpoint:** `/<short_key>`
- **Method:** `GET`
- **Behavior:**
  1. Attempts `HGET` from Redis for O(1) lookup.
  2. Fallback to PostgreSQL if Cache Miss.
  3. Uses atomic `F()` expressions to increment `analytics.click_count` and `user.click_sum`.

```mermaid
sequenceDiagram
    participant Client
    participant Django
    participant Redis
    participant Postgres

    Client->>Django: GET /<short_key>
    Django->>Redis: HGET urls <short_key>
    
    alt Cache Hit
        Redis-->>Django: Returns root_url
    else Cache Miss
        Redis-->>Django: null
        Django->>Postgres: SELECT root_url FROM URL WHERE key=<short_key>
        Postgres-->>Django: Returns root_url
        Django->>Redis: HSET urls <short_key> root_url
    end
    
    Django-->>Client: 302 Redirect to root_url
    
    par Async/Background Update
        Django->>Postgres: Atomic Update (analytics.click_count += 1)
        Django->>Postgres: Atomic Update (user.click_sum += 1)
    end
```

- **Response:** HTTP 302 Redirect to the `root_url`. Returns 404 if not found.

---

### 3. User Dashboard & Analytics
Fetches user-specific aggregated data.

- **Endpoint:** `/home/?tab=analytics`
- **Method:** `GET`
- **Authentication:** Required
- **Behavior:**
  1. Fetches all URLs belonging to the authenticated user.
  2. Utilizes `annotate(total_clicks_agg=Sum('analtyics__click_count'))` to attach total clicks to each URL object without N+1 queries.
  3. Reads `user.click_sum` for the global engagement stat.
- **Response:** Renders `home.html` populated with user metrics.

---

### 4. Delete URL
Removes a URL from both the database and the cache.

- **Endpoint:** `/delete/<short_key>`
- **Method:** `GET`
- **Authentication:** Required (User must own the URL)
- **Behavior:**
  1. Deletes URL from PostgreSQL (cascades to analytics).
  2. Executes `redis_client.hdel("urls", short_key)` to invalidate the cache.
- **Response:** Redirects to `/home`.

---

### 5. Edit URL Destination
Updates the destination URL for an existing short key.

- **Endpoint:** `/edit/<short_key>`
- **Method:** `POST`
- **Authentication:** Required (User must own the URL)
- **Payload (Form Data):**
  - `new_url` (string, required): The updated destination URL.
- **Behavior:**
  1. Updates `root_url` in PostgreSQL.
  2. Executes `redis_client.hset("urls", short_key, new_url)` to update the cache.
- **Response:** Redirects to `/url/<short_key>`.
