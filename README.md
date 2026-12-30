# KRISHIMENTT

A full-stack agricultural platform connecting Indian farmers with nearby agricultural labourers, equipment listings, route optimization, and market/scheme information.

- **Live App:** https://krishimentt.gauravahire1122.workers.dev
- **Backend API:** https://krishimentt1-api.onrender.com/api/
- **API Health Check:** https://krishimentt1-api.onrender.com/api/health/

[![React 18 + Vite 5](https://img.shields.io/badge/Frontend-React%2018%20%2B%20Vite%205-61DAFB?logo=react&logoColor=white)](./project/package.json)
[![Django 6.0.4 + DRF](https://img.shields.io/badge/Backend-Django%206.0.4%20%2B%20DRF-092E20?logo=django&logoColor=white)](./backend/requirements.txt)
[![PostgreSQL](https://img.shields.io/badge/Database-Neon%20PostgreSQL-4169E1?logo=postgresql&logoColor=white)](./backend/backend/settings.py)
[![Cloudflare + Render](https://img.shields.io/badge/Deploy-Cloudflare%20%2B%20Render-F38020?logo=cloudflare&logoColor=white)](./project/wrangler.jsonc)

---

## Why This Exists

Small and medium farmers often rely on fragmented word-of-mouth networks to hire seasonal agricultural workers, buy or sell used farming equipment, and navigate nearby mandis or government support. **KRISHIMENTT** brings role-based job matching, equipment inquiries, route planning, and multilingual access (`en`, `mr`, `hi`) into one web platform.

### Verified Working Modules

| Module | Capabilities | Key Routes / Apps |
| :--- | :--- | :--- |
| **Authentication & JWT** | Role-based signup/login (`farmer` / `labour`), email or username sign-in, JWT access + refresh rotation, labour availability toggle | `/login`, `/signup`, `/api/auth/*` |
| **Equipment Marketplace** | Create/browse/filter equipment listings, persistent image uploads (`Equipment.image`), buyer inquiries, in-app seller notifications | `/equipment/buy`, `/equipment/sell`, `/equipment/:id`, `/api/equipment/*`, `/api/buy-equipment/` |
| **Jobs & Labour Matching** | Farmers post jobs with radius/wages; Haversine distance matching + expanding radius search; labourers apply, accept/reject, and complete work | `/upload-jobs`, `/jobs`, `/worker-applications`, `/my-applications`, `/api/jobs/*`, `/api/job-applications/*` |
| **Route Optimization & Maps** | Interactive `Leaflet` maps with Dijkstra local routing and Spatial Landmark Model (`SLM`) long-distance routing | `/jobs`, `/api/jobs/route/`, `backend/api/routing_service.py` |
| **Skills, Ratings & Earnings** | Labour skill profiles, farmer ratings on completed applications, automatic `LabourEarning` creation and summary stats | `/skills`, `/earnings`, `/api/labour-skills/*`, `/api/labour-ratings/*`, `/api/labour-earnings/*` |
| **Notifications & Email** | In-app notification feed with mark-all-read; Resend HTTPS transactional email on equipment inquiries with `reply_to` | `/notifications`, `/api/notifications/*`, `backend/api/utils/email.py` |
| **AI Assistant** | Server-side proxy to Google Gemini or OpenAI for farming and platform Q&A | `AIAssistant.tsx`, `/api/ai/chat/` |
| **Schemes, Prices & i18n** | Government scheme browser, mandi/seed price view, and English (`en`), Marathi (`mr`), and Hindi (`hi`) translations | `/schemes`, `/market-prices`, `project/src/i18n.ts` |

---

## System Architecture

```mermaid
flowchart LR
  U["Browser (React 18 + Vite)"] -->|"Static Assets & SPA Routing"| CF["Cloudflare Workers Static Assets (krishimentt)"]
  U -->|"REST API + JWT Bearer"| RN["Render Free Web Service (Django 6.0.4 + Gunicorn)"]
  RN -->|"Static Admin/DRF Files"| WN["WhiteNoise (CompressedManifestStaticFilesStorage)"]
  RN -->|"PgBouncer Transaction Pool"| DB["Neon Free PostgreSQL (AWS Singapore)"]
  RN -->|"Media Uploads (Equipment.image)"| CL["Cloudinary Free Storage"]
  RN -->|"HTTPS Transactional Email"| RS["Resend Free API"]
```

Requests load the React SPA from Cloudflare Workers Static Assets and send authenticated REST calls to Django on Render, backed by Neon PostgreSQL, Cloudinary media storage, and Resend HTTPS email.

---

## Tech Stack & Free Deployment Stack

### Application Stack

| Layer | Technology & Verified Version | Source |
| :--- | :--- | :--- |
| **Frontend UI** | React `18.3.1`, TypeScript `5.5.3`, Vite `5.4.21`, Tailwind CSS `3.4.17` | [project/package.json](./project/package.json) |
| **State, Routing & Maps** | React Router `7.9.3`, Axios `1.11.0`, TanStack Query `5.90.3`, Leaflet `1.9.4` / React Leaflet `4.2.1` | [project/package.json](./project/package.json) |
| **Internationalization** | `i18next` `26.3.2`, `react-i18next` `17.0.8` (`en`, `mr`, `hi`) | [project/src/i18n.ts](./project/src/i18n.ts) |
| **Backend Framework** | Python `3.14` ([.python-version](./backend/.python-version)), Django `6.0.4`, DRF `3.17.1`, SimpleJWT `5.5.1` | [backend/requirements.txt](./backend/requirements.txt) |
| **WSGI, Static & DB** | Gunicorn `>=22.0.0`, WhiteNoise `>=6.7.0`, `dj-database-url>=2.3.0`, `psycopg[binary]>=3.1.12` | [backend/requirements.txt](./backend/requirements.txt) |
| **Media & Email** | `cloudinary>=1.41.0`, `django-cloudinary-storage>=0.4.1`, `resend>=2.0.0` | [backend/requirements.txt](./backend/requirements.txt) |

### Zero-Cost Deployment Infrastructure

| Component | Service & Configuration |
| :--- | :--- |
| **Frontend Hosting** | Cloudflare Workers Static Assets (Free, SPA fallback via `project/wrangler.jsonc`, worker `krishimentt`) |
| **Backend Hosting** | Render Free Web Service (Python `3.14`, Gunicorn, WhiteNoise static files, migrations on deploy) |
| **Database** | Neon Free PostgreSQL (AWS Singapore, PgBouncer pooler with `DISABLE_SERVER_SIDE_CURSORS=True` & `prepare_threshold=None`) |
| **Media Storage** | Cloudinary Free (persistent `Equipment.image` uploads via `STORAGES["default"]`) |
| **Email Service** | Resend Free HTTPS API (`resend` SDK, sandbox sender `onboarding@resend.dev`) |
| **Source Control & Auto-Deploy** | GitHub (`Gaurav-Ah/krishimentt1`, auto-deploys from `main`) |

---

## Important Free-Tier Notes

> [!NOTE]
> Render Free spins down after 15 minutes without inbound traffic and takes about a minute to wake up. Open https://krishimentt1-api.onrender.com/api/health/ before demos so the first login is fast.

> [!IMPORTANT]
> Resend's default `onboarding@resend.dev` sender delivers only to the Resend account owner's verified email until a custom domain is verified in Resend.

---

## API Overview

<details>
<summary>View API Endpoints</summary>

| Method | Endpoint | Auth | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health/` | Public | Database connectivity & service health check |
| `POST` | `/api/auth/register/` | Public (throttled) | Register `farmer` or `labour` account and issue JWT pair |
| `POST` | `/api/auth/login/` | Public (throttled) | Login with username or email and issue JWT pair |
| `POST` | `/api/auth/refresh/` | Public | Refresh expired JWT access token |
| `GET`, `PUT` | `/api/auth/me/availability/` | JWT | Read or toggle labour availability status |
| `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `/api/equipment/` | Read public / Write seller | List, search, filter, and manage equipment listings |
| `GET` | `/api/equipment/categories/` | Public | List equipment category choices |
| `GET` | `/api/equipment/conditions/` | Public | List equipment condition choices |
| `POST` | `/api/buy-equipment/` | Public | Submit equipment inquiry, save `Notification`, and send Resend email |
| `GET`, `POST`, `DELETE` | `/api/inquiries/`, `/api/inquiries/mine/` | `create` public / Read seller | Manage seller-scoped equipment inquiries |
| `GET`, `PATCH`, `DELETE` | `/api/notifications/`, `/api/notifications/mark_all_read/` | JWT | Read user notifications or mark all as read |
| `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `/api/jobs/` | JWT (`farmer` owns writes) | Manage farmer job postings |
| `GET` | `/api/jobs/nearby/` | JWT (`labour`) | Find open jobs within radius |
| `GET` | `/api/jobs/labour_count/` | JWT (`farmer`) | Count available nearby labourers |
| `POST` | `/api/jobs/<id>/apply/` | JWT (`labour`) | Apply to an open job |
| `GET`, `POST` | `/api/jobs/<id>/applications/`, `/api/jobs/<id>/respond_to_application/` | JWT (`farmer`) | View and accept/reject job applications |
| `GET` | `/api/jobs/route/` | JWT | Compute optimal route waypoints (Dijkstra / SLM) |
| `GET`, `POST`, `PATCH` | `/api/job-applications/` | JWT | View own applications or mark accepted application `completed` |
| `GET`, `POST` | `/api/labour-skills/` | JWT | Manage labour skill profiles |
| `GET`, `POST` | `/api/labour-ratings/`, `/api/labour-ratings/labour_ratings/`, `/api/labour-ratings/my_average_rating/` | JWT | Rate completed work and fetch average ratings |
| `GET`, `POST`, `PUT` | `/api/labour-earnings/`, `/api/labour-earnings/summary/`, `/api/labour-earnings/create_from_job/` | JWT | Track labour earnings and 6-month summary |
| `POST` | `/api/ai/chat/` | JWT | AI assistant chat proxy (Gemini / OpenAI) |

</details>

---

## Project Structure

```text
KRISHIMENTT/
├── backend/
│   ├── .env.example
│   ├── .python-version
│   ├── manage.py
│   ├── requirements.txt
│   ├── api/
│   │   ├── migrations/
│   │   ├── utils/
│   │   │   └── email.py
│   │   ├── views/
│   │   │   ├── ai_views.py
│   │   │   ├── auth_views.py
│   │   │   ├── buy_equipment.py
│   │   │   ├── earnings_views.py
│   │   │   ├── equipment_views.py
│   │   │   ├── error_handlers.py
│   │   │   ├── inquiry_views.py
│   │   │   ├── job_views.py
│   │   │   ├── notification_views.py
│   │   │   ├── rating_views.py
│   │   │   └── skills_views.py
│   │   ├── models.py
│   │   ├── routing_service.py
│   │   ├── serializers.py
│   │   ├── tests.py
│   │   └── urls.py
│   └── backend/
│       ├── settings.py
│       ├── urls.py
│       └── wsgi.py
├── project/
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   ├── wrangler.jsonc
│   ├── public/
│   └── src/
│       ├── components/
│       ├── contexts/
│       ├── hooks/
│       ├── locales/
│       ├── pages/
│       ├── routes/
│       ├── services/
│       ├── utils/
│       ├── App.tsx
│       └── i18n.ts
├── .gitignore
└── README.md
```

---

## Local Development Setup

### Prerequisites

- **Python:** `3.14` (see [backend/.python-version](./backend/.python-version); Django 6.0 requires Python 3.12–3.14)
- **Node.js:** `18+` (with `npm`)
- **Database:** Local SQLite works out of the box with no extra setup, or set `DATABASE_URL` to a Neon PostgreSQL connection string
- **Optional accounts:** Cloudinary (persistent media) and Resend (live HTTPS email)

### Backend Setup

**Windows PowerShell:**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py runserver 8000
```

**macOS / Linux Bash:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver 8000
```

### Frontend Setup

> Use `npm install` (not `npm ci`) because `project/package-lock.json` is not currently committed. Keep import paths exact-case (`src/components/Auth/`, not `auth/`) because Cloudflare/Linux builds are case-sensitive.

**Windows PowerShell:**
```powershell
cd project
npm install
Copy-Item .env.example .env
npm run dev
```

**macOS / Linux Bash:**
```bash
cd project
npm install
cp .env.example .env
npm run dev
```

### Environment Variables Reference

| Variable | Side | Required | Purpose | Safe Example |
| :--- | :--- | :--- | :--- | :--- |
| `DJANGO_SECRET_KEY` | Backend | Prod: Yes | Django cryptographic signing key | `replace-with-50-plus-char-random-secret` |
| `DJANGO_DEBUG` | Backend | Prod: `false` | Enables/disables debug mode and security headers | `true` (dev) / `false` (prod) |
| `DJANGO_ALLOWED_HOSTS` | Backend | Prod: Yes* | Comma-separated allowed hostnames (*auto-adds `RENDER_EXTERNAL_HOSTNAME`) | `localhost,127.0.0.1` |
| `DATABASE_URL` | Backend | Optional (SQLite fallback) | Neon PostgreSQL URL (use `-pooler` on Render) | `postgresql://user:pass@ep-demo-pooler.aws.neon.tech/neondb?sslmode=require` |
| `CORS_ALLOWED_ORIGINS` | Backend | Prod: Yes | Allowed frontend origins (scheme, no trailing slash) | `https://krishimentt.gauravahire1122.workers.dev` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Backend | Prod: Yes | Trusted origins for CSRF checks | `https://krishimentt.gauravahire1122.workers.dev` |
| `CLOUDINARY_CLOUD_NAME` | Backend | Optional | Cloudinary cloud name for `Equipment.image` | `demo-cloud` |
| `CLOUDINARY_API_KEY` | Backend | Optional | Cloudinary API key | `123456789012345` |
| `CLOUDINARY_API_SECRET` | Backend | Optional | Cloudinary API secret | `replace-with-cloudinary-secret` |
| `RESEND_API_KEY` | Backend | Optional | Resend HTTPS API key (falls back to console email if unset) | `re_example_key` |
| `RESEND_FROM_EMAIL` | Backend | Optional | Sender header for Resend emails | `KrishiMent <onboarding@resend.dev>` |
| `GEMINI_API_KEY` / `OPENAI_API_KEY` | Backend | Optional | Server-side AI assistant provider key | `replace-with-provider-key` |
| `VITE_API_URL` | Frontend | Yes | Backend API base URL baked into Vite bundle | `http://localhost:8000/api/` |

---

## Testing, Validation & Known Limitations

### Verified Commands

```bash
# Backend checks & unit tests (runs 17 tests in backend/api/tests.py using isolated test DB)
cd backend
python manage.py check
python manage.py test api

# Frontend typecheck, lint & production build
cd project
npx tsc --noEmit
npm run lint
npm run build
```

### Known Limitations

- **Free-tier cold starts:** Render Free sleeps after 15 minutes of inactivity (~1 min wake-up).
- **Resend sandbox mode:** `onboarding@resend.dev` only delivers to the Resend account owner's verified email until a custom domain is verified.
- **Missing lockfile:** `project/package-lock.json` is absent, which disables `npm ci` dependency caching in CI.
- **Bundle chunk size:** `npm run build` emits a Vite chunk-size warning for `ui-vendor` (~844 kB minified).
- **Legacy/inactive files:** `TodoPage.tsx` / `TodoViewSet` (not routed in `backend/api/urls.py`), `project/src/bolt-auth-temp/` (unrouted reference files), `kaggle`/`kagglesdk` in `requirements.txt`, and `backend/server.js` are present in the repo but unused by the active Django + React runtime.

---

## Roadmap / Future Scope

- Verify a custom sending domain in Resend and configure a custom domain on Cloudflare Workers / Render.
- Generate and commit `project/package-lock.json` for deterministic `npm ci` builds and CI caching.
- Further split `ui-vendor` (Radix / Lucide / Framer Motion) in `project/vite.config.ts` to eliminate the Vite chunk warning.
- Add GitHub Actions CI workflows for automated `manage.py test`, `eslint`, and `vite build` checks on pull requests.
- Add frontend unit tests (Vitest + React Testing Library) and end-to-end tests (Playwright), and wire or remove legacy `Todo` / Express files.

---

## Team & Contributors

Developed at the **Department of Artificial Intelligence & Data Science, K. K. Wagh Institute of Engineering Education and Research, Nashik (2023–2027 batch)**.

| Member | Role | Links |
| :--- | :--- | :--- |
| **Gaurav Ajit Ahire** | Frontend, n8n Automation & Deployment *(Free deployment stack: Cloudflare Workers Static Assets, Render Free, Neon Free PostgreSQL, Cloudinary Free, Resend Free & GitHub)* | [GitHub](https://github.com/Gaurav-Ah) · [Portfolio](https://gauravah.netlify.app/) |
| **Sushant Jayram Kanchalwad** | Backend & API | [GitHub](https://github.com/Sushant2397) |
| **Varad Patil** | Documentation, Validation & Testing | — |
| **Ruchita Chaudhari** | Research & UI/UX | — |

---

## Contributing, Security & License

- **Contributing:** Branch from `main`, keep all frontend import paths exact-case for Linux builds, run `python manage.py check`, `python manage.py test api`, and `npm run build` before opening a pull request, and never commit `.env` files, credentials, or `project/dist/`.
- **Security:** Keep `DJANGO_DEBUG=false` in production and provide `DJANGO_SECRET_KEY`, `DATABASE_URL`, `CLOUDINARY_*`, and `RESEND_API_KEY` solely via platform environment variables.
- **License:** No license file is currently specified in this repository.
