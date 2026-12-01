# Paradox Lab — Frontend

Interactive dark-themed deduction workspace built with Vite, React, TypeScript, and Tailwind CSS.

## Quick Start

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`, click **New Case**, and inspect the **Suspects**, **Clues**, and **Timeline** tabs (or press keys `1`–`3` in the workspace to switch tabs).

> **Windows PowerShell note:** If `npm` fails due to `npm.ps1` script execution policy, run `npm.cmd install`, `npm.cmd run dev`, and `npm.cmd run build`.

## Build

```bash
npm run build
```

Runs `tsc -b && vite build` and outputs the production bundle to `dist/`.

## Switching to the Backend API

By default (when `VITE_API_BASE_URL` is unset), `src/api/caseApi.ts` reads the static public sample file `public/example_case_public.json` (which mirrors `shared/example_case_public.json` without exposing `solution`).

To connect to the backend once available:

1. Copy `.env.example` to `.env`:
   ```env
   VITE_API_BASE_URL=http://localhost:8000
   ```
2. Restart `npm run dev` so Vite picks up the environment variable.
3. `caseApi.ts` will switch to:
   - `GET {VITE_API_BASE_URL}/cases/{caseId}` (`fetchCase`)
   - `POST {VITE_API_BASE_URL}/cases` (`createNewCase`)
   - `POST {VITE_API_BASE_URL}/cases/{caseId}/solve` (`solveCase`, typed against `docs/contract.md`)

## Key Files

- `src/api/caseApi.ts` — HTTP/mock abstraction layer for loading and solving cases
- `src/types/case.ts` — TypeScript contracts matching `shared/example_case_public.json` and `docs/contract.md`
- `src/pages/LandingPage.tsx` — Entry screen with the **New Case** action
- `src/pages/WorkspacePage.tsx` — Case header, tab navigation, and keyboard shortcuts
- `src/components/tabs/` — `SuspectsTab`, `CluesTab`, and `TimelineTab` views
- `public/example_case_public.json` — Local public case fixture served at `/example_case_public.json`
