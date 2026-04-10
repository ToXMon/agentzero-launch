# AgentZero Launch — Agent Documentation

## Repo Purpose
AI agent deployment platform for Akash Network ("The Vercel for AI Agents"). Users manage deployments, providers, and billing through a FastAPI backend + Next.js frontend. Includes automated SDL generation and multi-tier pricing.

## Tech Stack
- **Backend**: FastAPI (Python 3.13+) + Pydantic + Uvicorn + asyncpg
- **Frontend**: Next.js 16 (App Router, React 19, TypeScript, Tailwind CSS 4)
- **Database**: PostgreSQL (async via asyncpg)
- **Cache**: Redis
- **Payments**: Stripe
- **Auth**: OAuth (Google + GitHub)
- **Cloud**: Akash Network

## Module Map

| Directory | Purpose |
|-----------|---------|
| `backend/app/api/` | API endpoints — auth, billing, deployments, health, providers |
| `backend/app/core/` | Core config (pydantic_settings) + database setup |
| `backend/app/models/` | SQLAlchemy/Pydantic models — user, deployment, provider, billing |
| `backend/app/schemas/` | Pydantic request/response schemas |
| `backend/app/services/` | Business logic — deployment manager, SDL generator |
| `frontend/src/app/` | Next.js App Router — landing, dashboard, deployments, billing, auth |
| `frontend/src/components/` | Layout components — header, footer, layout wrapper |

## Global Standards
- Python backend uses pydantic_settings for all config (see `backend/app/core/config.py`)
- All API endpoints use async FastAPI with proper HTTP status codes
- Pydantic schemas for request/response validation
- Next.js App Router with TypeScript strict mode

## Environment Setup
All env vars defined in `.env.example`. Loaded via pydantic_settings `BaseSettings`:
- **App**: APP_NAME, APP_VERSION, DEBUG
- **Database**: DATABASE_URL (PostgreSQL async)
- **Cache**: REDIS_URL
- **Security**: SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
- **OAuth**: GOOGLE_CLIENT_ID/SECRET, GITHUB_CLIENT_ID/SECRET
- **Stripe**: STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET, STRIPE_PUBLISHABLE_KEY
- **Akash**: AKASH_NETWORK, AKASH_KEYRING_BACKEND, AKASH_WALLET_KEY

## Key Patterns

### FastAPI + Pydantic Settings
`backend/app/core/config.py` uses `pydantic_settings.BaseSettings` to auto-load env vars with defaults and type validation.

### SDL Generation
`backend/app/services/sdl_generator.py` generates Akash SDL templates based on deployment parameters.

### Next.js Frontend
Pages in `frontend/src/app/` follow App Router conventions with layout.tsx wrapping all pages.
