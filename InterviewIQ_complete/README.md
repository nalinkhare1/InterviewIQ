# InterviewIQ — AI Interview Coach

AI-powered interview coach analyzing what you say, how you say it, and how you look.

## Stack
- **Frontend**: Single HTML file (MediaPipe + Web Speech API)
- **Backend**: FastAPI + Google Gemini 1.5 Flash
- **Hosting**: GitHub Pages (frontend) + Render (backend)

---

## Local Setup

### 1. Backend

```bash
cd backend
pip install -r requirements.txt

# Set your Gemini API key
export GEMINI_API_KEY=your_key_here      # Linux/Mac
set GEMINI_API_KEY=your_key_here         # Windows CMD

uvicorn main:app --reload --port 8000
```

Test it: http://localhost:8000

### 2. Frontend

Open `frontend/index.html` directly in Chrome.
> ⚠️ Must use Chrome for Web Speech API. Firefox won't work.

The frontend already points to `http://localhost:8000` for local dev.

---

## Deploy to Production (Free)

### Backend → Render

1. Push this repo to GitHub
2. Go to https://render.com → New Web Service
3. Connect your repo, set root directory to `backend/`
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. Add env var: `GEMINI_API_KEY` = your key
7. Deploy → copy your Render URL (e.g. `https://interview-coach-api.onrender.com`)

### Frontend → GitHub Pages

1. In `frontend/index.html`, change:
   ```js
   const API_BASE = "https://your-render-url.onrender.com";
   ```
2. Push `frontend/` to GitHub
3. Settings → Pages → Source: main branch, `/frontend` folder
4. Your app is live at `https://yourusername.github.io/your-repo/`

---

## Features

| Feature | How it works |
|---|---|
| Eye contact | MediaPipe iris landmarks — measures gaze offset from center |
| Posture | MediaPipe pose — checks shoulder level + head position |
| Smile | Face mesh mouth corner lift detection |
| Filler words | Web Speech API live transcript, regex detection |
| Answer quality | Gemini 1.5 Flash — STAR method, depth, relevance |
| Scorecard | Per-answer breakdown with ring chart + STAR grid |
| Session report | AI summary with grade, strengths, action tips |

---

## Project Structure

```
interview-coach/
├── backend/
│   ├── main.py          ← FastAPI app
│   ├── requirements.txt
│   └── render.yaml      ← Render deployment config
└── frontend/
    └── index.html       ← Complete single-file app
```

---

## Next Steps (Step 9-10)
- [ ] Replace `.txt` download with actual PDF (add jsPDF to frontend)
- [ ] Add question categories (behavioral / technical / HR)
- [ ] Add a practice mode with instant feedback per sentence
