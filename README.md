# MindCompanion — AI-Powered Mental Health Chat Companion (Mock ML)

A fully runnable Django app with:
- User auth (register/login/logout), profiles
- Chatbot with **text emotion detection** (mock by default)
- Optional **camera emotion** capture (server-side simple heuristic)
- Mood dashboard with local, CDN-free charts
- Admin dashboard and data privacy controls

## Quickstart

```bash
python -m venv .venv
# Windows: .\.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt

# First-time setup
cp .env.example .env
python manage.py migrate

# Create an admin user (follow prompts)
python manage.py createsuperuser --email admin@example.com --username admin

# Load seed tips (optional — created by migration too)
# python manage.py loaddata fixtures/seed.json

python manage.py runserver
```

Open: http://127.0.0.1:8000

### Demo Accounts
- After running `createsuperuser`, use that account to access `/admin`.

## Environment Options
- `TEXT_MODEL_MODE`: `mock` (default). `download`/`local` placeholders are wired but not required.
- `USE_CAMERA_INFERENCE`: `false` by default. When `true`, server runs simple OpenCV heuristic on snapshots.

## Notes
- All CSS/JS are bundled locally (no CDNs).
- The **ML** is intentionally light-weight (mock rules) so it runs offline. You can later swap in Transformers by extending `apps/mlcore/utils.py`.

## Structure
```
mindcompanion/
  apps/
    accounts/
    chatapp/
    mood/
    mlcore/
    core/
  templates/
  static/
  manage.py
  ...
```

## Troubleshooting
- If port 8000 is busy: `python manage.py runserver 8001`
- OpenCV install issues on macOS: try `pip install opencv-python-headless`.
- Static not loading in DEBUG=False: ensure `DEBUG=True` in `.env` for local dev.
