# Paradox Lab

> *Every clue tells a story. Not every story is true.*

An interactive procedural detective game paired with a built-in AI & Data Structures/Algorithms (DSA) Lab.

## Repository Structure

| Folder | Purpose | Status |
| :--- | :--- | :--- |
| `frontend/` | Vite + React + TypeScript + Tailwind indie detective UI | Active |
| `shared/` | Shared case JSON schemas (`example_case.json`, `example_case_public.json`) | Active |
| `docs/` | API, solver, and ML contracts & notes | Active |
| `backend/` | Python FastAPI service: generator, validator, accuse/solver/ranking endpoints | Active |
| `solver/` | Classical DSA logic solver (DFS, BFS, rules, graph) | Active |
| `ml/` | Suspect ranker dataset, features & Scikit-learn model | Active |

## Quick Start (run the whole project)

Prerequisites: **Python 3.10+** and **Node.js 18+**. Run the backend and frontend in two separate terminals from the repo root.

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000 --reload
```

Check it is alive: open `http://localhost:8000/health` → `{"status":"ok"}`.

### 2. ML ranker (train once after cloning)

The trained model `ml/suspect_ranker.joblib` is **not committed** (it is gitignored), so every clone trains its own. Training is deterministic (fixed seed `42`).

From the repo root:

```bash
python ml/train.py
```

Expected output ends with:

```
Dataset size: 446 suspect rows across 90 case(s)
Accuracy: 1.0000
F1 score: 1.0000
Saved model: .../ml/suspect_ranker.joblib
```

Until it is trained, `GET /cases/{case_id}/ranking` returns `status: "model not trained"` with empty rankings.

To verify the ML pipeline, run from the repo root:

```bash
python -m pytest ml -q
```

### 3. Frontend (second terminal)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`, pick a mystery template and difficulty, and click **OPEN NEW CASE** to inspect **Suspects**, **Clues**, **Timeline**, and **Solver** (press keys `1`–`4` to switch tabs).

> **Windows PowerShell note:** if `npm` fails due to script execution policy, use `npm.cmd install`, `npm.cmd run dev`, and `npm.cmd run build`.

## Tests

```bash
cd backend
python -m pytest tests -q
```

```bash
python -m pytest ml -q
```

See [frontend/README.md](frontend/README.md) for backend API integration (`VITE_API_URL`), port troubleshooting, and build instructions.
