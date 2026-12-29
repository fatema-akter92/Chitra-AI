# 🎨 Chitra AI — Natural Language Image Generation Platform

![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Django](https://img.shields.io/badge/Django-6-092E20?style=for-the-badge&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django_REST-Framework-ff1709?style=for-the-badge&logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14%2B-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-v4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![HuggingFace](https://img.shields.io/badge/Hugging_Face-FLUX.1--schnell-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black)

---

**Chitra AI** is a full-stack AI image generation web application built with **React 19** and **Django 6 / DRF**. Users write a natural-language prompt, pick an aspect ratio and quality tier, and generate images via **Hugging Face Inference Providers**—with API credentials kept strictly on the server and every generated image saved to each user's private history.

---

## 🌟 Key Features

1. **Prompt-to-Image Generation:** Live prompt validation, built-in prompt-writing guide, and instant image rendering with generation metadata.
2. **Multiple Sizes & Quality Tiers:** Supports `1024×1024`, `1024×1536`, and `1536×1024` resolutions with `standard` and `high` quality sampler mapping.
3. **Private Paginated History:** Browse, preview, download (with descriptive filenames), regenerate, or delete your own generated images.
4. **Secure Account & JWT Auth:** Registration, login, profile management, and password change using in-memory access tokens + `httpOnly` rotating refresh cookies and an `Origin` CSRF guard.
5. **Swappable Provider & Storage Layers:** Clean service abstractions for `HuggingFaceProvider` / `StubProvider` (offline development without a token) and `LocalImageStorage`.
6. **Accessible Modern UI:** Dark and light themes, keyboard navigation, reduced-motion support, and responsive layout.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 19, JavaScript, Vite, Tailwind CSS v4, React Router |
| **Backend** | Django 6, Django REST Framework, SimpleJWT |
| **Database** | PostgreSQL 14+ |
| **AI Provider** | Hugging Face Inference Providers (`black-forest-labs/FLUX.1-schnell`) |
| **Testing** | Pytest (Backend), Vitest (Frontend) |
| **CI/CD & Hosting** | GitHub Actions, Vercel (Frontend), Hostinger VPS + CloudPanel (Backend) |

---

## 📁 Project Structure

```text
chitra-ai/
├── backend/
│   ├── config/                # settings (base, dev, prod, test), urls, exception_handler
│   ├── accounts/              # user model, JWT cookie auth, Origin guard
│   ├── images/                # GeneratedImage model, provider & storage services, API views
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── styles/tokens.css  # design tokens
│       ├── lib/               # API client, auth, theme, formatting
│       ├── components/ui/     # reusable UI components
│       └── features/          # auth, generator, history
├── .github/workflows/         # CI tests, secret scan, and deployment workflows
├── deploy/                    # VPS bootstrap, gunicorn service, nginx/CloudPanel config
└── docs/                      # DESIGN_SYSTEM.md & DEPLOYMENT.md
```

---

## 🚀 Local Setup

**Prerequisites:** Python 3.12+, Node.js 20+, PostgreSQL 14+

### 1. Create Database

```bash
createdb chitra_ai
```

### 2. Backend Setup

```bash
cd backend
python3 -m venv .venv
# On Windows: .venv\Scripts\activate
# On macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
```

Update `backend/.env`:

```env
DJANGO_SECRET_KEY=<your-generated-secret-key>
DATABASE_URL=postgres://YOUR_USER@localhost:5432/chitra_ai
HF_TOKEN=hf_your_token_here
IMAGE_PROVIDER=huggingface     # or `stub` to run offline without an HF token
CORS_ALLOWED_ORIGINS=http://localhost:5173
```

Run migrations and start the server:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Backend API runs at `http://localhost:8000`.

> **Tip:** Set `IMAGE_PROVIDER=stub` in `.env` to test the full flow offline without a Hugging Face token.

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

---

## 🧪 Running Tests

```bash
# Backend tests (uses stub provider & temp media dir)
cd backend && pytest

# Frontend tests
cd frontend && npm test
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/auth/register/` | Create a new account |
| `POST` | `/api/auth/login/` | Sign in & receive access token + refresh cookie |
| `POST` | `/api/auth/refresh/` | Rotate refresh cookie & issue new access token |
| `POST` | `/api/auth/logout/` | Blacklist refresh token & clear cookie |
| `GET` / `PATCH` | `/api/auth/me/` | Read or update user profile |
| `POST` | `/api/auth/password/` | Change password |
| `POST` | `/api/images/generate/` | Generate an image from prompt |
| `GET` | `/api/images/` | List paginated image history |
| `GET` / `DELETE` | `/api/images/{id}/` | Retrieve or delete a generated image |
| `GET` | `/api/images/options/` | Supported sizes, qualities, and active model |
| `GET` | `/api/health/` | Health check endpoint |

---

## 🔒 Security Highlights

- `HF_TOKEN` stays strictly server-side and is never exposed in API responses or logs.
- Access tokens are stored in memory (not `localStorage`), paired with `httpOnly`, `Secure`, `SameSite=None` rotating refresh cookies.
- Cookie-authenticated endpoints validate the `Origin` header against `CORS_ALLOWED_ORIGINS`.
- User data isolation: every image query is scoped to `request.user`.

---

## 📚 Additional Documentation

- [Deployment Guide](docs/DEPLOYMENT.md)
- [Design System](docs/DESIGN_SYSTEM.md)
