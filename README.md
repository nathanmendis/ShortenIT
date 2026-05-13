# ShortenIt - Enterprise URL Shortener

An extremely fast, highly scalable URL shortener and analytics dashboard built by Nathan Mendis.

## Architecture & Features

- **Blazing Fast Redirects**: Utilizes **Redis HashMaps** for `O(1)` memory lookups, entirely bypassing the relational database during URL redirection for incredibly low latency.
- **Race-Condition Safe Analytics**: Implements PostgreSQL row-level locking using Django's `F()` expressions to atomically update click counts, ensuring no lost data even during viral traffic bursts.
- **Optimized Dashboard Reads**: Eliminates the `N+1` query problem by utilizing Django's `annotate()` and leverages a denormalized `click_sum` field on the User model for instant `O(1)` statistical reads.
- **Containerized Stack**: Uses Docker Compose to orchestrate PostgreSQL and Redis, ensuring the environment is identical across development and production.
- **Modern UI**: Built with Tailwind CSS, featuring a beautiful authenticated dashboard, interactive Chart.js analytics graphs, and fully responsive layouts.

## Tech Stack
- **Backend Framework**: Django (Python)
- **Primary Database**: PostgreSQL
- **Caching Layer**: Redis
- **Frontend**: HTML5, Tailwind CSS, Chart.js
- **Containerization**: Docker Compose

## Contact
Built with ❤️ by **Nathan Mendis**.
- [Portfolio](https://nathanmendis.in/)
- [LinkedIn](https://www.linkedin.com/in/nathan-mendis-a2318122a/)
