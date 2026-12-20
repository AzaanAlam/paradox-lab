import { useEffect, useState } from 'react';
import { listCases } from '../api/caseApi';
import { DeskCardIcon, MagnifyingGlassBadge } from '../components/IndieProps';
import type { CaseSummary } from '../types/case';

interface LandingPageProps {
  onNewCase: (template: string, difficulty: string) => void;
  onOpenCase: (caseId: string) => void;
  isLoading: boolean;
  error: string | null;
}

type TemplateChoice = 'theft' | 'missing_person' | 'murder';
type DifficultyChoice = 'easy' | 'medium' | 'hard';
type ModalKind = 'archive' | 'ai-lab' | null;

const TEMPLATE_OPTIONS: Array<{ id: TemplateChoice; label: string; available: boolean }> = [
  { id: 'theft', label: 'Theft', available: true },
  { id: 'missing_person', label: 'Missing Person', available: true },
  { id: 'murder', label: 'Murder', available: true },
];

const DIFFICULTY_OPTIONS: Array<{ id: DifficultyChoice; label: string; available: boolean }> = [
  { id: 'easy', label: 'Easy', available: true },
  { id: 'medium', label: 'Medium', available: true },
  { id: 'hard', label: 'Hard', available: true },
];

export function LandingPage({ onNewCase, onOpenCase, isLoading, error }: LandingPageProps) {
  const [selectedTemplate, setSelectedTemplate] = useState<TemplateChoice>('theft');
  const [selectedDifficulty, setSelectedDifficulty] = useState<DifficultyChoice>('easy');
  const [modal, setModal] = useState<ModalKind>(null);
  const [archiveCases, setArchiveCases] = useState<CaseSummary[]>([]);
  const [archiveError, setArchiveError] = useState<string | null>(null);
  const [isLoadingArchive, setIsLoadingArchive] = useState(false);

  // Fetch the live archive list from GET /cases whenever the Archive modal opens.
  useEffect(() => {
    if (modal !== 'archive') return;
    let active = true;
    setIsLoadingArchive(true);
    setArchiveError(null);

    listCases()
      .then((cases) => {
        if (active) setArchiveCases(cases);
      })
      .catch((err) => {
        if (active) {
          setArchiveError(err instanceof Error ? err.message : 'Failed to load archive.');
        }
      })
      .finally(() => {
        if (active) setIsLoadingArchive(false);
      });

    return () => {
      active = false;
    };
  }, [modal]);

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
            {selectedTemplate.replace('_', ' ')} // {selectedDifficulty}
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
                disabled={!item.available}
                onClick={() => {
                  if (item.available) setSelectedTemplate(item.id);
                }}
                aria-pressed={active}
                title={item.available ? item.label : `${item.label} template coming soon`}
                className={`relative flex flex-col items-center justify-center border-2 px-[0.6vw] py-[1.1vw] text-center transition-all ${
                  !item.available
                    ? 'cursor-not-allowed border-[#9b7a56]/60 bg-[#dfd0b4]/55 opacity-70'
                    : active
                      ? '-translate-y-0.5 border-[#9c681c] bg-[#fff8e8] shadow-[0_4px_0_#785235]'
                      : 'border-[#9b7a56] bg-[#ead8b7]/80 hover:bg-[#f6ebd3]'
                }`}
              >
                <DeskCardIcon kind={item.id} />
                <span className="mt-[0.4vw] text-[clamp(11px,1.05vw,16px)] font-extrabold text-[#261811]">
                  {item.label}
                </span>
                {!item.available && (
                  <span className="mt-[0.25vw] border border-[#7f2319]/60 bg-[#f6e7c8] px-[0.4vw] py-[0.06vw] font-typewriter text-[clamp(8px,0.62vw,10px)] font-bold uppercase tracking-wider text-[#7f2319]">
                    Coming soon
                  </span>
                )}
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
                disabled={!diff.available}
                onClick={() => {
                  if (diff.available) setSelectedDifficulty(diff.id);
                }}
                title={diff.available ? diff.label : `${diff.label} difficulty coming soon`}
                className={`inline-flex items-center gap-[0.45vw] text-[clamp(11px,1.05vw,16px)] font-bold text-[#261811] focus:outline-none ${
                  diff.available ? 'cursor-pointer' : 'cursor-not-allowed opacity-55'
                }`}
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
                  {!diff.available && (
                    <span className="ml-1 font-typewriter text-[0.7em] font-normal uppercase">
                      (soon)
                    </span>
                  )}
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
              <div className="mt-4 max-h-72 space-y-2.5 overflow-y-auto text-sm text-[#3d281c]">
                {isLoadingArchive && (
                  <p className="font-typewriter text-xs text-[#634636]">Loading archive...</p>
                )}
                {archiveError && (
                  <p className="border border-crimson-700 bg-crimson-500/15 p-2 font-typewriter text-xs text-crimson-900">
                    [ERROR] {archiveError}
                  </p>
                )}
                {!isLoadingArchive && !archiveError && archiveCases.length === 0 && (
                  <p className="font-typewriter text-xs text-[#634636]">No cases stored yet.</p>
                )}
                {archiveCases.map((entry) => (
                  <div
                    key={entry.case_id}
                    className="flex items-center justify-between gap-3 border-2 border-[#9b7a56] bg-[#ead8b7] p-3"
                  >
                    <div className="min-w-0">
                      <div className="truncate font-bold text-[#261811]">{entry.title}</div>
                      <div className="font-typewriter text-xs uppercase text-[#634636]">
                        {entry.case_id} · {entry.template} · {entry.difficulty}
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        setModal(null);
                        onOpenCase(entry.case_id);
                      }}
                      className="wax-seal-cta shrink-0 rounded-full px-4 py-1.5 font-pixel text-sm text-parchment-100"
                    >
                      Open
                    </button>
                  </div>
                ))}
              </div>
            ) : (
              <div className="mt-4 space-y-3 text-sm text-[#3d281c]">
                <p>
                  Compare <strong>DFS</strong>, <strong>BFS</strong>, <strong>Best-First</strong>,
                  and <strong>ML-guided A*</strong> with animated SearchTree playback and live ML vs
                  Logic disagreement.
                </p>
                <div className="flex flex-wrap justify-end gap-2">
                  <button
                    type="button"
                    onClick={() => {
                      setModal(null);
                      onOpenCase('case_showcase_ambiguous');
                    }}
                    className="border-2 border-[#3d2316] bg-[#ead8b7] px-3 py-1.5 font-pixel text-xs font-bold text-[#261811] hover:bg-white"
                  >
                    Ambiguous Demo
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setModal(null);
                      onOpenCase('case_showcase_disagree');
                    }}
                    className="wax-seal-cta shrink-0 rounded-full px-4 py-1.5 font-pixel text-sm text-parchment-100"
                  >
                    ML vs Logic Demo
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
