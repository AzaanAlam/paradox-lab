import { getSuspectPortraitMap, SuspectPortrait } from '../SuspectPortrait';
import type { CaseData } from '../../types/case';

interface CaseFileTabProps {
  caseData: CaseData;
  inspectedClueCount: number;
  disabledClueCount: number;
  onNavigate: (tab: 'suspects' | 'clues' | 'timeline' | 'board' | 'solver' | 'charts') => void;
}

export function CaseFileTab({
  caseData,
  inspectedClueCount,
  disabledClueCount,
  onNavigate,
}: CaseFileTabProps) {
  const portraits = getSuspectPortraitMap(caseData.suspects, caseData.case_id);
  const firstEvent = caseData.timeline[0];

  return (
    <div className="animate-page-in grid min-h-[420px] gap-0 overflow-hidden md:grid-cols-[1fr_14px_1fr]">
      {/* Left open book page */}
      <div className="notebook-paper flex flex-col justify-between p-6">
        <div className="space-y-4">
          <div className="flex items-center justify-between border-b-2 border-[#c9b084] pb-2">
            <h2 className="font-pixel text-2xl font-bold text-[#261811]">
              {caseData.case_id.replace('case_', 'Case #').replace(/_/g, ' ')}
            </h2>
            <span className="animate-stamp-slam border-2 border-crimson-500 px-2 py-0.5 font-pixel text-xs font-bold uppercase tracking-wider text-crimson-500">
              Open
            </span>
          </div>

          <div className="flex items-start gap-4">
            {/* Pixel-art crime scene vignette card */}
            <div className="relative h-28 w-28 shrink-0 overflow-hidden border-2 border-[#3d2316] bg-[#1e2144] shadow-md">
              <svg viewBox="0 0 32 32" className="h-full w-full" shapeRendering="crispEdges">
                <rect width="32" height="32" fill="#232852" />
                <rect x="4" y="4" width="1" height="1" fill="#fff7d6" />
                <rect x="26" y="6" width="1" height="1" fill="#fff7d6" />
                <rect x="19" y="3" width="1" height="1" fill="#c7d2fe" />
                <rect x="6" y="5" width="5" height="5" fill="#fef3c7" />
                <rect x="8" y="5" width="4" height="4" fill="#232852" />
                <rect x="13" y="13" width="15" height="14" fill="#17142b" />
                <rect x="12" y="11" width="17" height="3" fill="#0e0c1a" />
                <rect x="16" y="17" width="3" height="3" fill="#f5c542" />
                <rect x="22" y="17" width="3" height="3" fill="#f5c542" />
                <rect x="19" y="22" width="3" height="5" fill="#0d0b14" />
                <rect x="0" y="27" width="32" height="5" fill="#18121f" />
                {/* Police line tape */}
                <g transform="rotate(-10 16 26)">
                  <rect x="-2" y="24" width="36" height="4" fill="#eab308" />
                  <rect x="2" y="25" width="4" height="2" fill="#1c1917" />
                  <rect x="9" y="25" width="6" height="2" fill="#1c1917" />
                  <rect x="18" y="25" width="5" height="2" fill="#1c1917" />
                  <rect x="26" y="25" width="4" height="2" fill="#1c1917" />
                </g>
              </svg>
            </div>

            <div className="space-y-1.5">
              <h3 className="font-pixel text-2xl font-bold leading-tight text-[#261811]">
                {caseData.title}
              </h3>
              <p className="font-typewriter text-sm leading-snug text-[#4e3626]">
                {firstEvent
                  ? `${firstEvent.description} at the ${firstEvent.location} (${firstEvent.time}).`
                  : 'Inspect the dossier, link clues, and expose the culprit.'}
              </p>
            </div>
          </div>
        </div>

        <div className="mt-6">
          <div className="mb-2 flex items-center justify-between">
            <h4 className="font-pixel text-lg font-bold text-[#261811]">Suspects:</h4>
            <button
              type="button"
              onClick={() => onNavigate('suspects')}
              className="font-typewriter text-xs font-bold text-[#6d3cd4] underline hover:text-[#4c1d95]"
            >
              View all ({caseData.suspects.length})
            </button>
          </div>
          <div className="flex flex-wrap gap-2.5">
            {caseData.suspects.slice(0, 5).map((suspect) => {
              const portrait = portraits.get(suspect.suspect_id);
              return (
                <button
                  key={suspect.suspect_id}
                  type="button"
                  onClick={() => onNavigate('suspects')}
                  className="group flex flex-col items-center border-2 border-[#7b5b3b] bg-[#f8f0dc] p-1 shadow-sm transition hover:-translate-y-0.5 hover:border-[#6d3cd4]"
                >
                  {portrait && (
                    <SuspectPortrait
                      portrait={portrait}
                      alt={suspect.name}
                      className="h-14 w-14"
                    />
                  )}
                  <span className="mt-1 font-typewriter text-[11px] font-bold text-[#261811]">
                    {suspect.name}
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Book center spine */}
      <div className="notebook-spine hidden md:block" aria-hidden="true" />

      {/* Right open book page */}
      <div className="notebook-paper flex flex-col justify-between p-6">
        <div className="space-y-4">
          <h2 className="border-b-2 border-[#c9b084] pb-2 font-pixel text-2xl font-bold text-[#261811]">
            Your Task:
          </h2>
          <p className="font-typewriter text-base leading-relaxed text-[#3a271b]">
            Investigate the evidence, connect suspects on the board, and name the culprit.
          </p>

          <div className="grid grid-cols-3 gap-2.5 pt-2">
            <div className="border-2 border-[#b99b6d] bg-[#f9f3e2] p-2.5 text-center">
              <div className="font-pixel text-2xl font-bold text-[#261811]">
                {caseData.suspects.length}
              </div>
              <div className="font-typewriter text-[11px] font-bold uppercase text-[#634636]">
                Suspects
              </div>
            </div>
            <div className="border-2 border-[#b99b6d] bg-[#f9f3e2] p-2.5 text-center">
              <div className="font-pixel text-2xl font-bold text-[#261811]">
                {caseData.clues.length}
              </div>
              <div className="font-typewriter text-[11px] font-bold uppercase text-[#634636]">
                Clues
              </div>
            </div>
            <div className="border-2 border-[#b99b6d] bg-[#f9f3e2] p-2.5 text-center">
              <div className="font-pixel text-2xl font-bold text-[#261811]">
                {caseData.timeline.length}
              </div>
              <div className="font-typewriter text-[11px] font-bold uppercase text-[#634636]">
                Events
              </div>
            </div>
          </div>

          <ul className="space-y-1.5 pt-2 font-typewriter text-xs text-[#4a3224]">
            <li>
              {inspectedClueCount > 0 ? '☑' : '☐'} Clues inspected: {inspectedClueCount} /{' '}
              {caseData.clues.length}
            </li>
            <li>
              {disabledClueCount > 0 ? '☑' : '☐'} What-If clues toggled: {disabledClueCount}
            </li>
            <li>☐ Test your theory on the Board or accuse a suspect</li>
          </ul>
        </div>

        <div className="mt-6 flex flex-col gap-2.5">
          <button
            type="button"
            onClick={() => onNavigate('clues')}
            className="pixel-btn-purple w-full py-3 font-pixel text-xl font-bold tracking-wide"
          >
            Start Investigation ▸
          </button>
          <div className="grid grid-cols-2 gap-2.5">
            <button
              type="button"
              onClick={() => onNavigate('board')}
              className="border-2 border-[#5a3b24] bg-[#ead9b6] py-2 font-pixel text-sm font-bold text-[#261811] transition hover:bg-[#fff8e8]"
            >
              Open Board
            </button>
            <button
              type="button"
              onClick={() => onNavigate('solver')}
              className="border-2 border-[#2b1f3b] bg-[#261f33] py-2 font-pixel text-sm font-bold text-[#f5cb73] transition hover:brightness-110"
            >
              AI Lab ✦
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
