# Paradox Lab

> *Every clue tells a story. Not every story is true.*

An interactive procedural detective game paired with a built-in AI & Data Structures/Algorithms (DSA) Lab.

## Repository Structure

| Folder | Purpose | Status |
| :--- | :--- | :--- |
| `frontend/` | Vite + React + TypeScript + Tailwind indie detective UI | Active |
| `shared/` | Shared case JSON schemas (`example_case.json`, `example_case_public.json`) | Active |
| `docs/` | API & solver output contracts (`contract.md`) | Active |
| `backend/` | Python FastAPI service & case validation | Placeholder (`.gitkeep`) |
| `solver/` | Classical DSA logic solver (DFS + backtracking) | Placeholder (`.gitkeep`) |
| `ml/` | Suspect ranker dataset & Scikit-learn model | Placeholder (`.gitkeep`) |

## Running the Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`, pick a mystery template and difficulty on the detective desk, and click **OPEN NEW CASE** to inspect **Suspects**, **Clues**, and **Timeline** (press `1`–`3` to switch tabs).

See [frontend/README.md](frontend/README.md) for backend API integration (`VITE_API_BASE_URL`) and build instructions.
