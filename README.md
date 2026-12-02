# 🎄 Christmas Wishlist

A holiday wishlist app for families and friend groups. Everyone makes a list, shares it with their groups,
and claims the gifts they plan to buy so nobody ends up giving the same thing twice.

- **Svelte 5** frontend (Vite)
- **FastAPI** backend (SQLAlchemy 2)
- **PostgreSQL** database

In production it's a single container (FastAPI serving the API and the built frontend) plus Postgres.

## How it works

1. **First run:** the app asks you to create the admin account (username + password).
2. **The admin creates groups** in the Workshop. Each group gets an invite link.
3. **People open the invite link** and create an account with just a **name and PIN**. They're added to that group automatically.
   Someone who already has an account can open another group's link and choose "Log in instead" to join it too.
4. **Everyone builds a wishlist.** It's visible to everyone in every group they belong to.
5. **People claim gifts** ("I'll get this"). Everyone else viewing that list sees it's taken and who took it.
   **The list owner never sees claims**, so surprises stay surprises.
6. **My Shopping List** shows everything you've claimed, grouped by recipient.

### Admin tools (Workshop)

- Create, rename, and delete groups
- Copy invite links, or generate a new link (the old one stops working)
- Add existing people to a group, or remove them
- Rename people, reset forgotten PINs (this logs them out everywhere), delete accounts

The admin is also a regular user: they can add themselves to a group, keep a wishlist, and claim gifts.

### Security notes

- Passwords and PINs are hashed with scrypt.
- After 5 wrong PINs for a name, logins for that name are locked for 5 minutes.
  (The counter is in memory, so it resets on restart and is per API process.)
- Sessions are random bearer tokens stored hashed in the database and last 60 days (`SESSION_DAYS`).
- Wishlist links are limited to `http://` / `https://`.
- PINs are convenient, not strong. Run this behind HTTPS if it's reachable from the internet.

## Deploy

The whole app ships as **one image**: FastAPI serves both the API and the built Svelte frontend on port 8000.
It needs a PostgreSQL database next to it. The root `Dockerfile` builds it.

The database connection is set with `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`
(or a single `DATABASE_URL`, which takes precedence). On startup the app waits up to 90 seconds
(`DB_WAIT_SECONDS`) for the database to accept connections, then creates its tables.

### Published images

The GitHub Actions workflow (`.github/workflows/deploy.yml`) publishes the image on every push to `main`:

- **`ghcr.io/citadelhosts/wishlistapp:latest`** — the default, published on every push with no setup.
  This is what the compose files reference, so most people never build the app themselves.
- **Your CitadelHosts registry** (`christmas-wishlist:latest`) — optional. Only published when the
  two `REGISTRY_*` secrets are configured; see the CitadelHosts section below.

You can always build your own variant from the `Dockerfile` and point the compose files at it.

### CitadelHosts

CitadelHosts runs prebuilt images, so you don't build anything locally — you just import a compose file.
There are two image sources to choose from.

**Option A — use the published ghcr.io image (default, recommended).**
Open Apps → Create Application → Import from docker-compose.yml, paste `citadelhosts-compose.yml`,
click Parse & preview, then Create. It uses `ghcr.io/citadelhosts/wishlistapp:latest`, which is kept
up to date automatically — no build, no push, no secrets.

**Option B — use your own published variant.**
If you want to run a custom build, publish it to your CitadelHosts Smart Image Registry first, then
import `citadelhosts-compose-own-registry.yml` (identical except the image is `christmas-wishlist:latest`).
The registry resolves your space from the credentials, so the image needs no namespace prefix.

Publish your variant either way:

- **GitHub Actions (automatic):** push this project to a GitHub repo and add two repository secrets:
  `REGISTRY_USERNAME` (your CitadelHosts username) and `REGISTRY_PASSWORD` (an API token `cht_...`
  with read + write scope, from Dashboard → Profile → API Keys). When those secrets exist,
  `.github/workflows/deploy.yml` additionally builds and pushes `christmas-wishlist:latest` to
  CitadelHosts on every push to `main`. Without them, only the ghcr.io image is published.
- **Docker CLI (manual)**, from the project folder:

  ```bash
  docker build -t registry.citadelhosts.com/christmas-wishlist:latest .
  docker login registry.citadelhosts.com
  docker push registry.citadelhosts.com/christmas-wishlist:latest
  ```

  For `docker login`, use your username and an API token as the password.

**Then, for either option:**

**Deploy it** to your Territory. You'll be asked for two values: `DB_PASSWORD` and
`POSTGRES_PASSWORD`. **Enter the same password for both.** Pick a strong one; you won't need to type it again.

**Open the Access Link** and create the admin account. Invite links use the address you're viewing
the app at, so copy them from the Access Link (or your custom domain if you add one).
Leave CitadelHosts' "Require Authentication" toggle **off**, or your family won't be able to open invite links.

Notes on the CitadelHosts compose files:

- Containers in one app share a network, so the app reaches Postgres at `{CONTAINER_NAME=db}` (localhost), not `db`.
- Only the app's port is published. Postgres has no `ports:` entry, so it isn't exposed.
- Database data lives in the `pgdata` named volume.
- To update: for the ghcr.io image a new `latest` is published on each upstream push, so just
  redeploy/restart the app in CitadelHosts; for your own registry, push a new image first, then redeploy.

### Your own server (Docker Compose)

This defaults to the published `ghcr.io/citadelhosts/wishlistapp:latest` image, so no local build is needed:

```bash
cp .env.example .env   # then edit POSTGRES_PASSWORD
docker compose up -d
```

To run your own build instead of the published image:

```bash
APP_IMAGE=christmas-wishlist:local docker compose up -d --build
```

Open http://localhost:8080 and create the admin account. Put it behind HTTPS (e.g. Caddy or a
reverse proxy) if it's reachable from the internet.

## Local development

Requires Python 3.12+, Node 20+, and a PostgreSQL database.

```bash
createdb wishlist   # or use the db service: docker compose up -d db (and publish port 5432)
```

**Backend** (http://localhost:8000):

```bash
cd backend
python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
DB_HOST=localhost DB_USER=wishlist DB_PASSWORD=wishlist DB_NAME=wishlist .venv/bin/uvicorn app.main:app --reload
```

**Frontend** (http://localhost:5173, proxies `/api` to the backend):

```bash
cd frontend
npm install
npm run dev
```

**Tests** use a separate database (`wishlist_test` by default, or set `DATABASE_URL`). They drop and recreate its tables:

```bash
cd backend && .venv/bin/pytest
```

Tables are created automatically on startup. There are no migrations yet; if you change the models
after deploying, add Alembic.

## API overview

| Area | Endpoints |
| --- | --- |
| Setup | `GET /api/setup/status`, `POST /api/setup` |
| Auth | `POST /api/auth/login` (name + PIN), `POST /api/auth/admin-login`, `POST /api/auth/logout`, `GET /api/me`, `POST /api/me/pin`, `POST /api/me/password` |
| Joining | `GET /api/join/{code}`, `POST /api/join/{code}/register`, `POST /api/join/{code}` (existing account) |
| Wishlists | `GET /api/items/mine`, `POST /api/items`, `PATCH/DELETE /api/items/{id}`, `GET /api/users/{id}/items`, `GET /api/groups/{id}` |
| Claims | `POST/DELETE /api/items/{id}/claim`, `GET /api/claims/mine` |
| Admin | `/api/admin/groups[...]`, `/api/admin/users[...]` |

Interactive docs are at `/docs` on the backend.
