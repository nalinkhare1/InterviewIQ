# InterviewIQ — Deployment Guide (Step 10)

## Project Structure
```
InterviewIQ/
├── backend/
│   └── main.py          ← FastAPI backend
├── frontend/
│   └── index.html       ← Single-file frontend (open directly in Chrome)
├── requirements.txt     ← Python deps
├── render.yaml          ← Render auto-deploy config
└── README.md
```

---

## Step 1 — Deploy Backend to Render (free)

1. Push your project to a **GitHub repo** (public or private).

2. Go to [https://render.com](https://render.com) → **New → Web Service**

3. Connect your GitHub repo.

4. Render will auto-detect `render.yaml`. If not, set manually:
   - **Runtime:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Root Directory:** `.` (or `backend/` if you moved main.py there)

5. Under **Environment Variables**, add:
   ```
   GEMINI_API_KEY = <your key from https://aistudio.google.com/app/apikey>
   ```

6. Click **Deploy**. Wait ~2 min. Your backend URL will look like:
   ```
   https://interviewiq-backend.onrender.com
   ```

7. Test it: open `https://interviewiq-backend.onrender.com/health` in browser.
   You should see: `{"status":"ok","gemini_configured":true}`

---

## Step 2 — Update API_BASE in index.html

Open `index.html`, find line ~1177:
```javascript
const API_BASE = "http://localhost:8000";   // ← replace with Render URL after deploy
```

Change it to your Render URL:
```javascript
const API_BASE = "https://interviewiq-backend.onrender.com";
```

Save the file.

---

## Step 3 — Deploy Frontend to GitHub Pages (free)

1. In your GitHub repo, go to **Settings → Pages**

2. Set source: **Deploy from branch → main → / (root)**
   > If `index.html` is inside a `frontend/` folder, set the source to `/frontend`

3. Click **Save**. GitHub will publish in ~1 min.

4. Your app will be live at:
   ```
   https://<your-username>.github.io/<repo-name>/
   ```

---

## Running Locally (no deploy needed)

```bash
# Terminal 1 — backend
export GEMINI_API_KEY="your_key_here"
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# Then just open frontend/index.html in Chrome
# (use Live Server extension in VS Code for best results)
```

> ⚠️ Chrome blocks mic/webcam on `file://` URLs.  
> Use VS Code Live Server or `python -m http.server 5500` in the frontend folder.

---

## PDF Report (Step 9 — already integrated)

The "Download PDF Report" button generates a **real PDF** using jsPDF + autoTable with:
- Cover page: grade badge, summary, behavioral snapshot, strengths/focus cards, action tip
- Page 2+: full per-answer table + individual question cards with scores, transcripts, feedback

No server needed — runs entirely in the browser.

---

## Free Tier Notes

| Service | Limit | Impact |
|---------|-------|--------|
| Render free | Spins down after 15 min idle | First request after idle takes ~30s |
| Gemini free | 15 req/min, 1500/day | Fine for interviews |
| GitHub Pages | 1 GB, 100 GB bandwidth/month | Way more than enough |

To avoid Render cold starts, you can ping `/health` on page load (already done in the frontend).
