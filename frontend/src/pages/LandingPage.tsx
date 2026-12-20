import { useState } from 'react';
import { DeskCardIcon, MagnifyingGlassBadge } from '../components/IndieProps';
import type { Difficulty, GameMode } from '../types/case';

interface LandingPageProps {
  onNewCase: (mode: GameMode, difficulty: Difficulty) => void;
  isLoading: boolean;
  error: string | null;
}

type ModalKind = 'archive' | 'ai-lab' | null;

const TEMPLATE_OPTIONS: Array<{ id: GameMode; label: string }> = [
  { id: 'murder', label: 'Murder' },
  { id: 'theft', label: 'Theft' },
  { id: 'missing_person', label: 'Missing Person' },
];

const DIFFICULTY_OPTIONS: Array<{ id: Difficulty; label: string }> = [
  { id: 'easy', label: 'Easy' },
  { id: 'medium', label: 'Medium' },
  { id: 'hard', label: 'Hard' },
];

export function LandingPage({ onNewCase, isLoading, error }: LandingPageProps) {
  const [selectedTemplate, setSelectedTemplate] = useState<GameMode>('murder');
  const [selectedDifficulty, setSelectedDifficulty] = useState<Difficulty>('easy');
  const [modal, setModal] = useState<ModalKind>(null);

  return (
    <div className="relative h-screen w-screen select-none overflow-hidden bg-[#1e1510]">
      {/* Clean Text-Free Pixel-Art Office Backdrop (edge-to-edge full screen, crisp pixel rendering) */}
      <img
        src="/landing-scene.jpg"
        alt="Paradox Lab Detective Office"
        draggable={false}
        className="pixelated-art h-full w-full object-fill"
      />

      {/* Soft Radial Room Dimming Pulse (keeps lamp area warm while outer room dims naturally) */}
      <div
        aria-hidden="true"
        className="animate-room-dim pointer-events-none absolute inset-0"
        style={{
          background:
            'radial-gradient(circle at 12.5% 45%, rgba(12, 5, 2, 0.04) 0%, rgba(10, 4, 2, 0.5) 42%, rgba(8, 3, 1, 0.78) 100%)',
        }}
      />

      {/* Soft Unclipped Warm Lamp Bulb Glow (zero sharp edges) */}
      <div
        aria-hidden="true"
        className="animate-lamp-flicker pointer-events-none absolute left-[1%] top-[35%] h-[36%] w-[24%] rounded-full blur-2xl"
        style={{
          background:
            'radial-gradient(circle at 48% 36%, rgba(255, 224, 130, 0.52) 0%, rgba(232, 168, 56, 0.22) 45%, transparent 75%)',
        }}
      />

      {/* Indie Pixel-Art Coffee Smoke Wisps starting right from Mug Rim */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute left-[13.8%] top-[64.5%] h-[14.5%] w-[6.2%]"
      >
        <svg viewBox="0 0 36 44" className="h-full w-full overflow-visible" shapeRendering="crispEdges">
          {/* Wispy Pixel Trail 1 (left-center) */}
          <g className="animate-pixel-steam-1">
            <rect x="11" y="34" width="2" height="3" fill="#d8c39b" fillOpacity="0.55" />
            <rect x="10" y="30" width="2" height="4" fill="#f5e9cf" fillOpacity="0.65" />
            <rect x="12" y="26" width="2" height="4" fill="#f5e9cf" fillOpacity="0.6" />
            <rect x="11" y="22" width="2" height="3" fill="#e8d5b0" fillOpacity="0.48" />
            <rect x="13" y="18" width="1" height="2" fill="#fff8e8" fillOpacity="0.35" />
          </g>
          {/* Wispy Pixel Trail 2 (center-right) */}
          <g className="animate-pixel-steam-2">
            <rect x="20" y="35" width="2" height="3" fill="#d8c39b" fillOpacity="0.5" />
            <rect x="21" y="31" width="2" height="4" fill="#f5e9cf" fillOpacity="0.62" />
            <rect x="19" y="27" width="3" height="4" fill="#f5e9cf" fillOpacity="0.58" />
            <rect x="20" y="23" width="2" height="3" fill="#e8d5b0" fillOpacity="0.42" />
            <rect x="18" y="19" width="2" height="2" fill="#fff8e8" fillOpacity="0.32" />
          </g>
          {/* Wispy Pixel Trail 3 (center) */}
          <g className="animate-pixel-steam-3">
            <rect x="15" y="35" width="3" height="3" fill="#d8c39b" fillOpacity="0.55" />
            <rect x="16" y="30" width="2" height="5" fill="#f5e9cf" fillOpacity="0.65" />
            <rect x="14" y="26" width="2" height="4" fill="#f5e9cf" fillOpacity="0.55" />
            <rect x="16" y="22" width="2" height="3" fill="#e8d5b0" fillOpacity="0.4" />
            <rect x="15" y="18" width="1" height="2" fill="#fff8e8" fillOpacity="0.28" />
          </g>
        </svg>
      </div>

      {/* Top Wooden HUD Content aligned inside top bar */}
      <header className="absolute inset-x-0 top-0 z-20 flex h-[11.2%] items-center justify-between px-[3.2%]">
        <div className="flex items-center gap-[1vw]">
          <MagnifyingGlassBadge />
          <div className="leading-tight">
            <h1 className="font-pixel text-[clamp(20px,2.3vw,36px)] font-bold tracking-wide text-parchment-100 drop-shadow-[0_2px_0_#1a0d07]">
              PARADOX <span className="text-brass-400">LAB</span>
            </h1>
            <p className="font-typewriter text-[clamp(10px,0.92vw,14px)] text-parchment-200/95 drop-shadow-[0_1px_0_#1a0d07]">
              Every clue tells a story. Not every story is true.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-[0.9vw]">
          <button
            type="button"
            onClick={() => setModal('archive')}
            className="border-2 border-[#24130b] bg-gradient-to-b from-[#9c6543] to-[#633d23] px-[1.3vw] py-[0.45vw] font-pixel text-[clamp(12px,1.05vw,16px)] font-semibold tracking-wide text-parchment-100 shadow-brassBtn transition hover:brightness-110 active:translate-y-0.5"
          >
            Archive
          </button>
          <button
            type="button"
            onClick={() => setModal('ai-lab')}
            className="border-2 border-[#24130b] bg-gradient-to-b from-[#9c6543] to-[#633d23] px-[1.3vw] py-[0.45vw] font-pixel text-[clamp(12px,1.05vw,16px)] font-semibold tracking-wide text-parchment-100 shadow-brassBtn transition hover:brightness-110 active:translate-y-0.5"
          >
            AI Lab
          </button>
        </div>
      </header>

      {/* Interactive Dossier Controls mounted cleanly on the blank open parchment pages */}
      <main className="absolute left-[26%] top-[28.5%] z-20 flex h-[52.5%] w-[48%] flex-col justify-between px-[2.4%] py-[2%]">
        {/* Top Stamp Row */}
        <div className="flex items-center justify-between">
          <span className="-rotate-3 border-[2.5px] border-crimson-500 px-[0.9vw] py-[0.12vw] font-pixel text-[clamp(13px,1.35vw,20px)] font-bold tracking-wider text-crimson-500">
            UNSOLVED
          </span>
          <span className="font-typewriter text-[clamp(10px,0.95vw,14px)] font-bold uppercase tracking-wider text-[#634636]">
            Dossier // case_001
          </span>
        </div>

        {/* Mystery Template Cards */}
        <div className="grid grid-cols-3 gap-[1.4vw]">
          {TEMPLATE_OPTIONS.map((item) => {
            const active = selectedTemplate === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => setSelectedTemplate(item.id)}
                aria-pressed={active}
                className={`flex flex-col items-center justify-center border-2 px-[0.6vw] py-[1.1vw] text-center transition-all ${
                  active
                    ? '-translate-y-0.5 border-[#9c681c] bg-[#fff8e8] shadow-[0_4px_0_#785235]'
                    : 'border-[#9b7a56] bg-[#ead8b7]/80 hover:bg-[#f6ebd3]'
                }`}
              >
                <DeskCardIcon kind={item.id} />
                <span className="mt-[0.4vw] text-[clamp(11px,1.05vw,16px)] font-extrabold text-[#261811]">
                  {item.label}
                </span>
              </button>
            );
          })}
        </div>

        {/* Real Interactive Difficulty Radio Buttons */}
        <div className="flex items-center justify-center gap-[2.4vw]">
          {DIFFICULTY_OPTIONS.map((diff) => {
            const active = selectedDifficulty === diff.id;
            return (
              <button
                key={diff.id}
                type="button"
                onClick={() => setSelectedDifficulty(diff.id)}
                className="inline-flex cursor-pointer items-center gap-[0.45vw] text-[clamp(11px,1.05vw,16px)] font-bold text-[#261811] focus:outline-none"
              >
                <span
                  className={`flex h-[1.2em] w-[1.2em] shrink-0 items-center justify-center rounded-full border-2 border-[#3d2316] ${
                    active ? 'bg-[#3d2316] text-[#f5e9cf]' : 'bg-[#f5e9cf]'
                  }`}
                >
                  {active && (
                    <svg
                      viewBox="0 0 12 12"
                      className="h-[0.72em] w-[0.72em]"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="2.4"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    >
                      <polyline points="2.2,6.4 4.9,9.1 9.8,3.1" />
                    </svg>
                  )}
                </span>
                <span className={active ? 'font-extrabold text-[#261811]' : 'font-semibold text-[#4a3224]'}>
                  {diff.label}
                </span>
              </button>
            );
          })}
        </div>

        {error && (
          <div
            role="alert"
            className="border-2 border-crimson-700 bg-crimson-500/15 px-2 py-1 text-center font-typewriter text-[clamp(10px,0.85vw,12px)] font-bold text-crimson-900"
          >
            [ERROR] {error}
          </div>
        )}

        {/* Real Crimson Wax-Seal CTA (scaled down & crisp pixel font) */}
        <div className="flex justify-center">
          <button
            type="button"
            onClick={() => onNewCase(selectedTemplate, selectedDifficulty)}
            disabled={isLoading}
            className="wax-seal-cta rounded-full px-[2.1vw] py-[0.42vw] font-pixel-btn text-[clamp(15px,1.55vw,23px)] font-normal tracking-[0.09em] text-[#fff6e6] drop-shadow-[0_2px_0_#3b0d09] transition disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isLoading ? 'OPENING CASE...' : 'OPEN NEW CASE'}
          </button>
        </div>
      </main>

      {/* Interactive Modal for Archive / AI Lab */}
      {modal && (
        <div
          role="dialog"
          aria-modal="true"
          className="absolute inset-0 z-40 flex items-center justify-center bg-black/70 p-4"
        >
          <div className="parchment-sheet w-full max-w-md p-6">
            <div className="flex items-center justify-between border-b-2 border-[#c9b28d] pb-2">
              <h2 className="font-pixel text-xl font-bold text-[#261811]">
                {modal === 'archive' ? 'Case Archive' : 'AI Lab Preview'}
              </h2>
              <button
                type="button"
                onClick={() => setModal(null)}
                className="border-2 border-[#3d2316] bg-[#ead8b7] px-2.5 py-0.5 font-mono text-xs font-bold text-[#261811] hover:bg-[#fff8e8]"
              >
                ✕
              </button>
            </div>

            {modal === 'archive' ? (
              <div className="mt-4 space-y-3 text-sm text-[#3d281c]">
                <div className="flex items-center justify-between border-2 border-[#9b7a56] bg-[#ead8b7] p-3">
                  <div>
                    <div className="font-bold text-[#261811]">Case #001 (Public Demo)</div>
                    <div className="font-typewriter text-xs text-[#634636]">
                      Source: example_case_public.json
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => {
                      setModal(null);
                      onNewCase(selectedTemplate, selectedDifficulty);
                    }}
                    className="wax-seal-cta rounded-full px-4 py-1.5 font-pixel text-sm text-parchment-100"
                  >
                    Open
                  </button>
                </div>
              </div>
            ) : (
              <div className="mt-4 space-y-3 text-sm text-[#3d281c]">
                <p>
                  The <strong>AI Lab</strong> connects to Azaan&apos;s Python backend to display
                  step-by-step <strong>DFS + Backtracking</strong> traces and ML suspect rankings.
                </p>
                <p className="border border-[#9b7a56] bg-[#ead8b7] p-2.5 font-typewriter text-xs">
                  Current mode: Static mock JSON (<code>example_case_public.json</code>). Set{' '}
                  <code>VITE_API_BASE_URL</code> to enable live solving.
                </p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
