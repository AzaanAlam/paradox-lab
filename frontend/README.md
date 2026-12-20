# Paradox Lab — Frontend

Retro pixel-art indie detective workspace built with **Vite**, **React**, **TypeScript**, and **Tailwind CSS** in a warm mahogany, parchment, brass, and crimson palette.

## Running the Full App (Frontend + Backend)

The frontend reads all case data from the FastAPI backend, so run **two** terminals:

**Terminal 1 — backend** (from the repo root):
```bash
cd backend
python -m uvicorn app.main:app --port 8000 --reload
```
Check it's alive: open `http://localhost:8000/health` → should show `{"status":"ok"}`.

**Terminal 2 — frontend**:
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`, pick a mystery template and difficulty, and click **OPEN NEW CASE** to inspect **Suspects**, **Clues**, **Timeline**, and **Solver** (press keys `1`–`4` to switch tabs).

> If the frontend shows `[ERROR] Cannot reach backend, is it running on port 8000?`, the backend (Terminal 1) isn't running. Start it and click **Reload**.

### "Address already in use" on port 8000
If the backend refuses to start because port 8000 is stuck on an old process, free it with:
```powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen | % { Stop-Process -Id $_.OwningProcess -Force }
```
Then restart the backend.

> **Windows PowerShell note:** If `npm` fails due to `npm.ps1` script execution policy, run `npm.cmd install`, `npm.cmd run dev`, and `npm.cmd run build`.

## Build

```bash
npm run build
```

Runs `tsc -b && vite build` and outputs the production bundle to `dist/`.

## Backend API

The backend URL lives in one place: the `VITE_API_URL` environment variable (default `http://localhost:8000`). The Vite dev server proxies `/api/*` to that URL in `vite.config.ts`, so the browser never makes a cross-origin request (no CORS issues).

To point at a different backend, copy `.env.example` to `.env`:
```env
VITE_API_URL=http://localhost:8000
```
Then restart `npm run dev`.

`src/api/caseApi.ts` exposes the API layer:
- `fetchCase(caseId)` → `GET {base}/cases/{caseId}`
- `createNewCase()` → opens the sample case
- `accuseSuspect(caseId, suspectId)` → `POST {base}/cases/{caseId}/accuse`
- `getSolverTrace(caseId)` → `GET {base}/cases/{caseId}/solver-trace-full`

## Key Files

- `src/api/caseApi.ts` — backend API layer (through the `/api` proxy)
- `src/types/case.ts` — TypeScript contracts matching `shared/example_case_public.json` and `docs/contract.md`
- `src/pages/LandingPage.tsx` — Indie detective desk title screen with **OPEN NEW CASE**, **Archive**, and **AI Lab** preview modals
- `src/pages/WorkspacePage.tsx` — Case header, brass tab navigation, and `[1-4]` keyboard shortcuts
- `src/components/IndieProps.tsx` — Pixel-art SVG desk & HUD icons
- `src/components/tabs/` — `SuspectsTab`, `CluesTab`, `TimelineTab`, and `SolverTab` views
- `public/landing-scene.jpg` — Pixel-art detective office desk backdrop
