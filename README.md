# CareerPilot AI

AI Resume Screening • ATS Analyzer • Interview Preparation • Placement Assistant

Built for B.Tech AI/ML final-year portfolio + placement season.

## What's included (MVP scope)

- JWT authentication (register/login)
- Resume upload & parsing (PDF/DOCX → structured data via spaCy + regex)
- Job description upload (paste or file)
- ATS Matching Engine (skill match, keyword/TF-IDF match, semantic similarity via sentence-transformers, education match)
- Skill gap analysis (matched/missing/priority skills)
- AI interview question generation (via Groq free-tier LLM API, with static fallback)
- Dashboard with score history trend chart

**Deliberately cut from the original 15-module spec** to be shippable solo in 2-4 weeks: coding practice tracker, placement readiness score, career/salary recommendations, admin dashboard, PDF report export. These are listed as "Roadmap" in this README — a good talking point in interviews ("I scoped an MVP under a deadline and documented what's next").

## Architecture

```
Browser (Vercel) → React SPA
        ↓ REST (JWT bearer)
FastAPI (Render free tier)
        ↓
MongoDB Atlas (free M0 cluster)
        ↓
Groq API (free tier) — interview question generation only
```

## Repo structure

```
careerpilot-ai/
├── backend/          FastAPI app — see backend/README.md
│   ├── app/
│   │   ├── api/v1/       route handlers (auth, resumes, job_descriptions, analysis, interview, dashboard)
│   │   ├── core/         config, db connection, security, auth dependency
│   │   ├── models/       Pydantic request/response schemas
│   │   └── services/     business logic — text extraction, resume parsing, ATS engine, interview generation
│   ├── requirements.txt
│   ├── render.yaml
│   └── .env.example
└── frontend/          React + Vite + Tailwind — see frontend/README.md
    ├── src/
    │   ├── pages/         Landing, Login, Register, Dashboard, Analyze, Interview
    │   ├── components/    Navbar, ScoreGauge (signature instrument-gauge component), ProtectedRoute
    │   ├── context/       AuthContext
    │   └── services/      api.js (axios client)
    ├── package.json
    ├── vercel.json
    └── .env.example
```

## Deployment — step by step

### 1. MongoDB Atlas (database) — ~5 min

1. Go to https://www.mongodb.com/cloud/atlas/register and create a free account.
2. Create a free **M0 cluster** (pick any nearby region).
3. Under **Database Access**, create a user with a username/password (save these).
4. Under **Network Access**, add IP `0.0.0.0/0` (allow from anywhere — needed since Render's IP isn't static).
5. Click **Connect → Drivers**, copy the connection string. It looks like:
   `mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority`
   Replace `<username>` and `<password>` with your real values.

### 2. Groq API key (for interview questions) — ~2 min

1. Go to https://console.groq.com/keys and sign up free.
2. Create an API key, copy it.
   (If you skip this step, the app still works — interview generation just returns a small static fallback question set instead of AI-generated ones.)

### 3. Backend on Render — ~10 min

1. Push this repo to your own GitHub account.
2. Go to https://render.com, sign up free, click **New → Web Service**.
3. Connect your GitHub repo, set **Root Directory** to `backend`.
4. Render should auto-detect `render.yaml` — if not, set manually:
   - Build command: `pip install -r requirements.txt && python -m spacy download en_core_web_sm`
   - Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables (Render dashboard → Environment):
   - `MONGODB_URI` = your Atlas connection string
   - `MONGODB_DB_NAME` = `careerpilot`
   - `SECRET_KEY` = any long random string (or let Render auto-generate)
   - `LLM_API_KEY` = your Groq key
   - `ALLOWED_ORIGINS` = `["https://your-frontend.vercel.app"]` (update after step 4 — you can redeploy after)
6. Deploy. First build takes ~5-8 min (installing spaCy model). Once live, visit `https://your-app.onrender.com/docs` to confirm the API is up.

**Free tier note:** Render's free web services spin down after 15 min of inactivity and take ~30-60s to wake up on the next request. Fine for a portfolio demo; mention this in interviews as a known tradeoff of free-tier hosting.

### 4. Frontend on Vercel — ~5 min

1. Go to https://vercel.com, sign up free, click **Add New → Project**.
2. Import the same GitHub repo, set **Root Directory** to `frontend`.
3. Add environment variable:
   - `VITE_API_BASE_URL` = `https://your-app.onrender.com/api/v1` (your Render URL from step 3)
4. Deploy. Vercel gives you a live URL like `https://careerpilot-ai.vercel.app`.
5. Go back to Render and update `ALLOWED_ORIGINS` to include this exact Vercel URL, then redeploy the backend (Render → Manual Deploy).

### 5. Verify end-to-end

1. Visit your Vercel URL.
2. Register an account.
3. Upload a resume (PDF/DOCX), paste a job description, run analysis.
4. Check the dashboard shows your score trend.
5. Generate interview questions from that analysis.

If something 401s or CORS-errors, it's almost always `ALLOWED_ORIGINS` on the backend not exactly matching your Vercel URL (including `https://`, no trailing slash).

## Local development

**Backend:**
```bash
cd backend
python -m venv venv && source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cp .env.example .env   # fill in MONGODB_URI at minimum
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

## Roadmap (not yet built — good to mention as "what's next")

- Coding practice recommender + progress tracking
- Placement readiness composite score (resume + coding + aptitude + communication)
- Career/role/salary recommendations
- Admin analytics dashboard
- Downloadable PDF reports
- Forgot-password email flow

## Talking points for placement interviews

- Explainable scoring: the ATS score is a transparent weighted combination (skill/keyword/semantic/education), not an opaque model output — you can defend every number.
- Hybrid NLP approach: keyword taxonomy + spaCy NER + sentence-transformer embeddings, chosen deliberately to run on free-tier CPU (no GPU dependency).
- Clear scope-cutting under a deadline, documented rather than hidden.
"# careerpilot-ai" 
