# High-Level Design (HLD) & Architecture

## 1. System Overview
ShortenIt is a scalable, highly performant URL Shortener service built to handle high-concurrency read and write operations. The platform allows users to convert long URLs into short, trackable links, while providing real-time analytics on link engagement.

## 2. Core Goals
- **Low Latency Redirection**: Redirecting users must be lightning fast (O(1) complexity).
- **High Availability**: The service should remain functional under heavy load.
- **Accurate Analytics**: Click tracking must avoid race conditions during viral traffic spikes.
- **Scalability**: The architecture must separate the caching layer from the persistent storage layer.

## 3. High-Level Architecture

```mermaid
graph TD
    Client([Client / Web Browser])
    subgraph Web Tier
        Django[Django Web Server]
    end
    subgraph Caching Tier
        Redis[(Redis Cache)]
    end
    subgraph Database Tier
        Postgres[(PostgreSQL)]
    end

    Client -- HTTP Request --> Django
    Django -- 1. Query Cache --> Redis
    Redis -. Cache Hit (O1) .-> Django
    Django -- 2. Cache Miss / Write --> Postgres
    Postgres -. Update Cache .-> Redis
```

The system follows a classic decoupled MVT (Model-View-Template) architecture layered with an in-memory cache.

### Components:
1. **Client / Browser**: Sends HTTP requests to the load balancer/web server.
2. **Web Server (Django/Gunicorn)**: Processes requests, handles authentication, and coordinates reads/writes.
3. **Caching Layer (Redis)**: Serves as the primary read-replica for URL redirections. If a URL is found in Redis, the database is bypassed entirely.
4. **Relational Database (PostgreSQL)**: Serves as the ultimate source of truth. Handles structured data storage (Users, URLs, Analytics) and atomic write operations.

### Data Flow: URL Redirection
1. Client requests `http://domain.com/<short_key>`.
2. Web Server queries **Redis** for `<short_key>`.
3. If Cache Hit -> Redirect immediately (Analytics tracked concurrently).
4. If Cache Miss -> Query **PostgreSQL**.
5. If found in Postgres -> Update Redis Cache -> Redirect.

## 4. Technical Stack
- **Backend**: Django 5.x (Python)
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Infrastructure**: Docker & Docker Compose
- **Frontend**: Tailwind CSS, Chart.js, HTML5
