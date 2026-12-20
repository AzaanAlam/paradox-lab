# Paradox Lab — Frontend

Retro pixel-art indie detective workspace built with **Vite**, **React**, **TypeScript**, and **Tailwind CSS** in a warm mahogany, parchment, brass, and crimson palette.

## Quick Start

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`, select a mystery template (**Murder**, **Theft**, **Missing Person**) and difficulty (**Easy**, **Medium**, **Hard**), and click **OPEN NEW CASE** to watch the mode's intro briefing and inspect the **Suspects**, **Clues**, and **Timeline** tabs (or press keys `1`–`3` in the workspace to switch tabs).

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
- `src/pages/LandingPage.tsx` — Indie detective desk title screen with **OPEN NEW CASE**, **Archive**, and **AI Lab** preview modals
- `src/pages/WorkspacePage.tsx` — Case header, brass tab navigation, and `[1-3]` keyboard shortcuts
- `src/components/IndieProps.tsx` — Pixel-art SVG desk & HUD icons
- `src/components/tabs/` — `SuspectsTab`, `CluesTab`, and `TimelineTab` views
- `public/landing-scene.jpg` — Pixel-art detective office desk backdrop
- `public/example_case_public.json` — Local public case fixture served at `/example_case_public.json`
