# Production Deployment Guide — ANTIGRAVITY

## Environment Setup
1. Set production environment variables in `.env`:
   ```bash
   ENV=production
   SECRET_KEY=generate_a_random_32_character_secret_key
   PORT=8000
   DATABASE_URL=sqlite:///./antigravity.db # or postgresql://user:pass@host/dbname
   ```

2. Install dependencies:
   ```bash
   uv sync --frozen
   ```

3. Run Uvicorn in production mode behind Nginx or Cloudflare:
   ```bash
   uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
   ```
