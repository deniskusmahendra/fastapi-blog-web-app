# FastAPI Blog

[![Live demo](https://img.shields.io/badge/live_demo-online-brightgreen)](https://fastapi-blog-web-app.onrender.com/)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-async-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)

A full-stack blog application built with **FastAPI**, **SQLAlchemy**, **PostgreSQL**, and **Jinja2**. It includes JWT authentication, user profiles with image uploads stored in **Cloudflare R2**, email-based password resets, and a responsive Bootstrap UI.

**Live demo:** https://fastapi-blog-web-app.onrender.com/

> The demo runs on Render's free tier, so the first request after a period of inactivity may take a while to wake up.

## Services

| Area | Service |
| --- | --- |
| Hosting | [Render](https://render.com/) — Docker web service |
| Database | [Neon](https://neon.tech/) — serverless PostgreSQL |
| Object storage | [Cloudflare R2](https://developers.cloudflare.com/r2/) — profile pictures |
| Transactional email | SMTP via `aiosmtplib` |
| Learning resource | [Corey Schafer's FastAPI tutorial series](https://www.youtube.com/@coreyms) |

This project follows Corey Schafer's FastAPI tutorial videos and extends the application with a production deployment: Neon PostgreSQL with Alembic migrations, Cloudflare R2 image storage, Docker on Render, health checks, security headers, and an automated test suite.

## Features

- Public post feed with pagination and a JavaScript-powered **Load More** button
- Post detail pages and per-author post lists
- User registration and login with JWT bearer tokens
- Create, edit, and delete posts with ownership checks
- Account settings:
  - Update username and email
  - Upload, replace, or remove a profile picture
  - Change password
  - Delete account and all associated posts
- Profile images are validated, cropped to 300×300 JPEG, and stored in Cloudflare R2
- Forgot-password and reset-password flow with hashed, expiring, single-use tokens sent by email
- Responsive Bootstrap UI with light/dark/auto themes
- `GET /health` endpoint that verifies database connectivity
- Security headers (`X-Frame-Options`, `X-Content-Type-Options`, HSTS, referrer policy)
- Async SQLAlchemy 2.0 data access and Alembic schema migrations
- Test suite using pytest, httpx, and `moto` to mock S3/R2

## Tech stack

| Layer | Tools |
| --- | --- |
| Backend | FastAPI, Pydantic v2, SQLAlchemy 2.0 (async), Alembic |
| Database | PostgreSQL (Neon in production, Docker locally) |
| Auth | PyJWT, `pwdlib` with Argon2 |
| Frontend | Jinja2, Bootstrap 5, vanilla ES modules |
| Storage | Cloudflare R2 via `boto3`, Pillow for image processing |
| Email | `aiosmtplib` |
| Tooling | `uv`, Ruff, djlint, pytest, moto, Docker |

## Architecture

```text
Browser
  │  HTML pages (Jinja2) + JSON API (fetch)
  ▼
FastAPI app on Render (Docker)
  ├── SQLAlchemy async engine ──► Neon PostgreSQL
  ├── boto3 (S3 API) ───────────► Cloudflare R2
  └── aiosmtplib ───────────────► SMTP provider
```

- **Server-rendered pages** handle navigation and the initial page load.
- **JSON endpoints** under `/api` power interactive features such as load-more pagination, post editing, profile updates, and authentication.
- **JWT access tokens** are issued by the login endpoint and sent as `Authorization: Bearer <token>` for protected requests.
- **Password reset tokens** are generated with `secrets`, stored as SHA-256 hashes, and expire after 60 minutes by default.
- **Profile images** are processed in a thread pool so Pillow and boto3 calls do not block the async event loop.

## Project structure

```text
fastapi-blog-web-app/
├── src/fastapi_blog_web_app/
│   ├── main.py              # App setup, page routes, error handlers, health check
│   ├── config.py            # pydantic-settings configuration
│   ├── database.py          # Async engine, session factory, Base
│   ├── models.py            # User, Post, PasswordResetToken
│   ├── schemas.py           # Pydantic request/response models
│   ├── auth.py              # JWT, password hashing, reset-token helpers
│   ├── image_utils.py       # Pillow processing and R2 upload/delete
│   ├── email_utils.py       # Async SMTP password-reset emails
│   ├── check_s3.py          # R2 connectivity check
│   ├── routers/
│   │   ├── users.py         # Registration, auth, account, image endpoints
│   │   └── posts.py         # Post CRUD and pagination
│   ├── alembic/             # Migration environment and versions
│   ├── templates/           # Jinja2 pages and email template
│   ├── static/              # CSS, JS modules, icons, default avatar
│   └── tests/               # pytest suite with database and S3 fixtures
├── Dockerfile               # Multi-stage uv build, non-root runtime
├── docker-compose.yaml      # Local PostgreSQL service
├── pyproject.toml           # Dependencies and tool configuration
├── uv.lock                  # Locked dependency resolution
└── .env.example             # Environment variable template
```

## Quick start

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- Docker (optional, for a local PostgreSQL container)
- A PostgreSQL database (local Docker or Neon)
- A Cloudflare R2 bucket (only required for profile picture uploads)

### 1. Clone and install

```bash
git clone git@github.com:deniskusmahendra/fastapi-blog-web-app.git
cd fastapi-blog-web-app
uv sync
```

### 2. Configure the environment

```bash
cp .env.example .env
```

Generate a secret key:

```bash
uv run python -c "import secrets; print(secrets.token_hex(32))"
```

Then fill in `.env`. A typical local configuration looks like this:

```dotenv
SECRET_KEY=replace-with-a-long-random-value
DATABASE_URL=postgresql+asyncpg://bloguser:blogpassword@localhost:5432/blogdb
FRONTEND_URL=http://localhost:8000

# Used by docker compose to create the local database
POSTGRES_USER=bloguser
POSTGRES_PASSWORD=blogpassword
POSTGRES_DB=blogdb

# Cloudflare R2
R2_ACCESS_KEY_ID=your-access-key-id
R2_SECRET_ACCESS_KEY=your-secret-access-key
R2_ENDPOINT_URL=https://<account-id>.r2.cloudflarestorage.com
R2_BUCKET_NAME=fastapi-blog
R2_PUBLIC_URL=https://pub-xxxxxxxx.r2.dev
R2_REGION=auto

# SMTP (needed for password reset emails)
MAIL_SERVER=smtp.example.com
MAIL_PORT=587
MAIL_USERNAME=your-smtp-username
MAIL_PASSWORD=your-smtp-password
MAIL_FROM=noreply@example.com
MAIL_USE_TLS=true
```

For Neon, use the connection string from the dashboard and change the scheme to `postgresql+asyncpg://`, keeping SSL enabled:

```dotenv
DATABASE_URL=postgresql+asyncpg://<user>:<password>@<neon-host>/<database>?ssl=require
```

### 3. Start PostgreSQL and run migrations

With the local Docker database:

```bash
docker compose up -d db
uv run alembic -c src/fastapi_blog_web_app/alembic.ini upgrade head
```

If you are using Neon instead, skip `docker compose` and run the Alembic command with the Neon `DATABASE_URL` in `.env`.

### 4. Run the app

```bash
uv run fastapi dev src/fastapi_blog_web_app/main.py
```

Open:

- App: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Environment variables

| Variable | Required | Description |
| --- | --- | --- |
| `SECRET_KEY` | Yes | Secret used to sign JWT access tokens |
| `DATABASE_URL` | Yes | SQLAlchemy async database URL (`postgresql+asyncpg://...`) |
| `R2_ACCESS_KEY_ID` | Yes | Cloudflare R2 API token access key |
| `R2_SECRET_ACCESS_KEY` | Yes | Cloudflare R2 API token secret |
| `R2_ENDPOINT_URL` | Yes | R2 S3 endpoint, `https://<account-id>.r2.cloudflarestorage.com` |
| `R2_BUCKET_NAME` | Yes | Bucket that stores profile pictures |
| `R2_PUBLIC_URL` | Yes | Public base URL for objects in the bucket |
| `R2_REGION` | No | R2 region, defaults to `auto` |
| `FRONTEND_URL` | No | Base URL used in password-reset links (defaults to `http://localhost:8000`) |
| `MAIL_SERVER` | No | SMTP host (defaults to `localhost`) |
| `MAIL_PORT` | No | SMTP port (defaults to `587`) |
| `MAIL_USERNAME` | No | SMTP username |
| `MAIL_PASSWORD` | No | SMTP password |
| `MAIL_FROM` | No | Sender address (defaults to `noreply@example.com`) |
| `MAIL_USE_TLS` | No | Enable STARTTLS (defaults to `true`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | JWT lifetime in minutes (defaults to `30`) |
| `RESET_TOKEN_EXPIRE_MINUTES` | No | Password-reset token lifetime (defaults to `60`) |
| `POSTS_PER_PAGE` | No | Page size for the web feed (defaults to `10`) |
| `MAX_UPLOAD_SIZE_BYTES` | No | Maximum profile image size (defaults to `5242880`, 5 MB) |
| `TEST_DATABASE_URL` | Tests only | PostgreSQL database used by pytest |
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | Docker only | Credentials for the local `docker compose` database |

The app will not start if a required variable is missing. Password reset emails require working SMTP settings; the rest of the app still works without them.

## API overview

All JSON endpoints are under `/api`. Protected endpoints require:

```http
Authorization: Bearer <access_token>
```

### Users

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `POST` | `/api/users` | No | Register a new user |
| `POST` | `/api/users/token` | No | Log in; form field `username` is the user's **email** |
| `GET` | `/api/users/me` | Yes | Get the current user |
| `POST` | `/api/users/forgot-password` | No | Request a password-reset email |
| `POST` | `/api/users/reset-password` | No | Reset password using an emailed token |
| `PATCH` | `/api/users/me/password` | Yes | Change the current user's password |
| `GET` | `/api/users/{user_id}` | No | Get a public user profile |
| `GET` | `/api/users/{user_id}/posts` | No | Get a user's posts with pagination |
| `PATCH` | `/api/users/{user_id}` | Yes | Update your own username/email |
| `DELETE` | `/api/users/{user_id}` | Yes | Delete your own account |
| `PATCH` | `/api/users/{user_id}/picture` | Yes | Upload a profile picture (`multipart/form-data`, field `file`) |
| `DELETE` | `/api/users/{user_id}/picture` | Yes | Remove your profile picture |

### Posts

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/posts?skip=0&limit=10` | No | Paginated post feed (`limit` 1–100) |
| `POST` | `/api/posts` | Yes | Create a post |
| `GET` | `/api/posts/{post_id}` | No | Get a single post |
| `PUT` | `/api/posts/{post_id}` | Yes | Replace a post you own |
| `PATCH` | `/api/posts/{post_id}` | Yes | Partially update a post you own |
| `DELETE` | `/api/posts/{post_id}` | Yes | Delete a post you own |

### Pages and health

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` or `/posts` | Home feed |
| `GET` | `/posts/{post_id}` | Post detail page |
| `GET` | `/users/{user_id}/posts` | Author's posts page |
| `GET` | `/login`, `/register`, `/account` | Auth and account pages |
| `GET` | `/forgot-password`, `/reset-password` | Password reset pages |
| `GET` | `/health` | Returns `{"status": "healthy"}` or `503` if the database is unreachable |

## Testing

The test suite uses a separate PostgreSQL database and a transactional rollback per test. S3/R2 calls are mocked with `moto`, and email sending is mocked in tests.

Create an empty test database (with the local Docker database running):

```bash
docker compose exec db createdb -U bloguser test_blogdb
```

Add the test database URL to `.env`:

```dotenv
TEST_DATABASE_URL=postgresql+psycopg://bloguser:blogpassword@localhost:5432/test_blogdb
```

Then run:

```bash
uv run pytest -v
```

The tests create and drop their own tables. Use a dedicated database — do not point `TEST_DATABASE_URL` at your development or production database.

## Docker

The `Dockerfile` uses a multi-stage build with `uv`, installs only production dependencies, and runs the app as a non-root user.

```bash
docker build -t fastapi-blog .
docker run --rm --env-file .env -p 8080:8080 fastapi-blog
```

The container runs `fastapi run` on port `8080` by default (override with `PORT`). `docker compose` in this repository starts **only PostgreSQL** for local development; use the command above to run the app container itself.

If `DATABASE_URL` points at `localhost`, remember that inside a container `localhost` refers to the container itself. Point the container at Neon, or attach it to the same Docker network and use the database service hostname instead.

## Deployment

### Render

1. Create a new **Web Service** on Render and connect this GitHub repository.
2. Choose the **Docker** runtime. Render will use the repository's `Dockerfile`.
3. Add the production environment variables:
   - `SECRET_KEY` — a new random value, not the local one
   - `DATABASE_URL` — Neon connection string using `postgresql+asyncpg://` and `?ssl=require`
   - `FRONTEND_URL` — the public Render URL, e.g. `https://fastapi-blog-web-app.onrender.com`
   - All `R2_*` variables
   - SMTP variables if password reset emails should be delivered
4. Set the health check path to `/health`.
5. Deploy. The Dockerfile reads `$PORT` and binds to `0.0.0.0` with proxy headers enabled.

Run Alembic migrations against Neon before the first deploy and whenever the schema changes:

```bash
uv run alembic -c src/fastapi_blog_web_app/alembic.ini upgrade head
```

Use the production `DATABASE_URL` when running that command (from your machine or a Render shell).

### Neon

1. Create a project and database in the Neon console.
2. Copy the connection string.
3. Change the scheme to `postgresql+asyncpg://` and keep `?ssl=require`.
4. Set it as `DATABASE_URL` locally and on Render.
5. Apply migrations with the Alembic command above.

### Cloudflare R2

1. Create an R2 bucket, e.g. `fastapi-blog`.
2. Create an R2 API token with **Object Read & Write** access.
3. Copy the access key ID and secret access key into `R2_ACCESS_KEY_ID` and `R2_SECRET_ACCESS_KEY`.
4. Set `R2_ENDPOINT_URL` to `https://<account-id>.r2.cloudflarestorage.com`.
5. Enable public access through an R2 custom domain or the `r2.dev` development URL and set `R2_PUBLIC_URL` to that base URL.
6. Set `R2_BUCKET_NAME` and leave `R2_REGION=auto`.
7. Verify the credentials:

```bash
uv run python -m fastapi_blog_web_app.check_s3
```

The check uploads and deletes a small test object under `profile_pics/`. Uploaded avatars are stored at `profile_pics/<uuid>.jpg` and served from `R2_PUBLIC_URL`.

## Background and credits

The application is based on **Corey Schafer's FastAPI tutorial series** on YouTube. His channel is a great resource for learning FastAPI, SQLAlchemy, authentication, and testing:

- YouTube: https://www.youtube.com/@coreyms

The deployed version of this project was extended with Neon PostgreSQL, Cloudflare R2 storage, Docker-based deployment on Render, health monitoring, security headers, and a production-oriented project layout.

## Author

**Denis Kusmahendra**

- GitHub: [@deniskusmahendra](https://github.com/deniskusmahendra)
- Live app: https://fastapi-blog-web-app.onrender.com/
