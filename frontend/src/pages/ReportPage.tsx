import { useEffect, useState } from 'react';
import { fetchRanking, getSolverTrace } from '../api/caseApi';
import { MagnifyingGlassBadge } from '../components/IndieProps';
import type { AccusationResult, CaseData, MlRankingResult, SolverResult } from '../types/case';

interface ReportPageProps {
  caseData: CaseData;
  accusedSuspectId: string | null;
  accusationResult: AccusationResult;
  onReopenCase: () => void;
  onBackHome: () => void;
}

export function ReportPage({
  caseData,
  accusedSuspectId,
  accusationResult,
  onReopenCase,
  onBackHome,
}: ReportPageProps) {
  const [solverResult, setSolverResult] = useState<SolverResult | null>(null);
  const [solverError, setSolverError] = useState<string | null>(null);
  const [isLoadingSolver, setIsLoadingSolver] = useState(true);
  const [mlRanking, setMlRanking] = useState<MlRankingResult | null>(null);

  useEffect(() => {
    let active = true;
    setIsLoadingSolver(true);
    setSolverError(null);

    getSolverTrace(caseData.case_id)
      .then((data) => {
        if (active) setSolverResult(data);
      })
      .catch((err) => {
        if (active) {
          setSolverError(err instanceof Error ? err.message : 'Failed to load solver trace.');
        }
      })
      .finally(() => {
        if (active) setIsLoadingSolver(false);
      });

    fetchRanking(caseData.case_id)
      .then((data) => {
        if (active) setMlRanking(data);
      })
      .catch(() => {
        if (active) setMlRanking({ status: 'model not trained', rankings: [] });
      });

    return () => {
      active = false;
    };
  }, [caseData.case_id]);

  const nameById = new Map(caseData.suspects.map((s) => [s.suspect_id, s.name]));
  const formatSuspect = (id: string) => `${nameById.get(id) ?? id} (${id})`;

  const culpritId = accusationResult.culprit_id;
  const effectiveAccusedId = accusationResult.accused_id ?? accusedSuspectId;
  const culpritLabel = accusationResult.culprit_name
    ? `${accusationResult.culprit_name} (${culpritId})`
    : formatSuspect(culpritId);

  // Prefer key_clues returned by POST /cases/{id}/accuse; fall back to linked clues.
  const keyClues =
    accusationResult.key_clues ??
    caseData.clues.filter((clue) => clue.linked_suspect_ids.includes(culpritId));
  const keyClueIds = new Set(keyClues.map((clue) => clue.clue_id));
  const otherClues = caseData.clues.filter((clue) => !keyClueIds.has(clue.clue_id));

  return (
    <div className="relative min-h-screen px-4 py-5 text-parchment-200 sm:px-8">
      <header className="wood-hud relative z-10 mx-auto max-w-5xl px-5 py-3.5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <MagnifyingGlassBadge />
            <div>
              <div className="flex flex-wrap items-center gap-2.5">
                <h1 className="text-lg font-black tracking-tight text-parchment-100 sm:text-xl">
                  Case Report — {caseData.title}
                </h1>
                <span className="border border-brass-500/60 bg-espresso-900 px-2 py-0.5 font-mono text-[11px] uppercase tracking-wider text-brass-300">
                  FILE // {caseData.case_id}
                </span>
              </div>
              <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-parchment-300">
                Final Verdict &amp; AI Comparison
              </p>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={onReopenCase}
              className="border-2 border-espresso-950 bg-wood-400 px-3.5 py-1.5 font-mono text-xs font-bold uppercase tracking-wider text-parchment-100 shadow-brassBtn transition hover:brightness-110"
            >
              Re-open Case
            </button>
            <button
              type="button"
              onClick={onBackHome}
              className="border-2 border-brass-300/70 bg-gradient-to-b from-brass-400 to-brass-700 px-3.5 py-1.5 font-mono text-xs font-bold uppercase tracking-wider text-espresso-950 shadow-brassBtn transition hover:brightness-110"
            >
              Back to Desk
            </button>
          </div>
        </div>
      </header>

      <main className="relative z-10 mx-auto max-w-5xl space-y-6 py-7">
        {/* Verdict & culprit reveal */}
        <section
          aria-label="Accusation result"
          className={`border-2 p-6 shadow-dossier ${
            accusationResult.correct
              ? 'border-sage-400 bg-sage-700/30'
              : 'border-crimson-400 bg-crimson-900/35'
          }`}
        >
          <p
            className={`font-mono text-xs font-black uppercase tracking-widest ${
              accusationResult.correct ? 'text-sage-400' : 'text-crimson-400'
            }`}
          >
            {accusationResult.correct ? 'Case Solved — Correct Accusation' : 'Wrong Accusation'}
          </p>
          <h2 className="mt-2 text-2xl font-black text-parchment-100">
            Actual Culprit: {culpritLabel}
          </h2>
          {effectiveAccusedId && (
            <p className="mt-1 font-mono text-sm text-parchment-200">
              Your accusation: <strong>{formatSuspect(effectiveAccusedId)}</strong>
            </p>
          )}
          {accusationResult.explanation && (
            <p className="mt-2 text-sm text-parchment-100/90">{accusationResult.explanation}</p>
          )}
          {accusationResult.solver_status && (
            <p className="mt-2 font-mono text-xs uppercase tracking-wider text-parchment-200/80">
              Solver status: <strong>{accusationResult.solver_status}</strong>
            </p>
          )}
        </section>

        {/* Key clues */}
        <section
          aria-label="Key clues"
          className="border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier"
        >
          <h2 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
            Key Clues Linked to Culprit
          </h2>
          {keyClues.length > 0 ? (
            <ul className="mt-3 space-y-2">
              {keyClues.map((clue) => (
                <li
                  key={clue.clue_id}
                  className="border border-brass-500/60 bg-espresso-900 px-4 py-3 text-sm text-parchment-100"
                >
                  <span className="mr-2 font-mono text-xs font-bold text-brass-300">
                    #{clue.clue_id}
                  </span>
                  {clue.description}
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-2 font-mono text-xs text-parchment-300/75">
              No clues directly linked to {formatSuspect(culpritId)}.
            </p>
          )}

          {otherClues.length > 0 && (
            <>
              <h3 className="mt-5 font-mono text-[11px] font-bold uppercase tracking-widest text-parchment-300">
                Other Case Clues
              </h3>
              <ul className="mt-2 space-y-1.5">
                {otherClues.map((clue) => (
                  <li
                    key={clue.clue_id}
                    className="border border-wood-600 bg-espresso-900/70 px-3 py-2 text-xs text-parchment-300"
                  >
                    <span className="mr-2 font-mono font-bold text-parchment-200">
                      #{clue.clue_id}
                    </span>
                    {clue.description}
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>

        {/* Solver vs ML comparison */}
        <div className="grid gap-5 lg:grid-cols-2">
          <section
            aria-label="Solver comparison"
            className="border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier"
          >
            <div className="flex items-center justify-between border-b border-wood-600 pb-2.5">
              <h2 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
                DSA Solver Result
              </h2>
              {solverResult && (
                <span className="border border-sage-400 bg-sage-500/20 px-2 py-0.5 font-mono text-[10px] font-bold uppercase text-sage-400">
                  {solverResult.status}
                </span>
              )}
            </div>

            {isLoadingSolver && (
              <p className="mt-3 font-mono text-xs text-parchment-300">Loading solver trace...</p>
            )}
            {solverError && (
              <p className="mt-3 font-mono text-xs text-crimson-400">[ERROR] {solverError}</p>
            )}
            {solverResult && (
              <div className="mt-3 space-y-3 font-mono text-xs">
                <p className="text-parchment-100">
                  Candidate solutions:{' '}
                  <strong className="text-sage-400">
                    {solverResult.candidate_solutions.map(formatSuspect).join(', ') || 'None'}
                  </strong>
                </p>
                <p className="text-parchment-300">
                  States explored: <strong>{solverResult.states_explored}</strong>
                  {solverResult.runtime_ms !== undefined && (
                    <> · Runtime: <strong>{solverResult.runtime_ms} ms</strong></>
                  )}
                </p>
                <p className="text-parchment-300">
                  Trace steps: <strong>{solverResult.trace.length}</strong>
                </p>
              </div>
            )}
          </section>

          <section
            aria-label="ML ranking comparison"
            className="border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier"
          >
            <div className="flex items-center justify-between border-b border-wood-600 pb-2.5">
              <h2 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
                ML Estimate Comparison
              </h2>
              <span className="border border-brass-500/60 bg-brass-500/15 px-2 py-0.5 font-mono text-[10px] font-bold uppercase text-brass-300">
                Model estimate, not proof
              </span>
            </div>
            {!mlRanking ? (
              <p className="mt-3 font-mono text-xs text-parchment-300">Loading ML estimate...</p>
            ) : mlRanking.status === 'model not trained' ? (
              <p className="mt-3 font-mono text-xs text-parchment-300">
                Status: <strong className="text-brass-300">model not trained</strong>
              </p>
            ) : (
              <ul className="mt-3 space-y-1.5 font-mono text-xs">
                {mlRanking.rankings.slice(0, 3).map((entry, idx) => (
                  <li key={entry.suspect_id} className="flex justify-between text-parchment-100">
                    <span>
                      #{idx + 1} {formatSuspect(entry.suspect_id)}
                    </span>
                    <span className="font-bold text-brass-300">
                      {Math.round(entry.score * 100)}%
                    </span>
                  </li>
                ))}
              </ul>
            )}
            <p className="mt-3 font-mono text-[11px] uppercase tracking-wider text-parchment-300/75">
              Scores are model estimates, not proof.
            </p>
          </section>
        </div>
      </main>
    </div>
  );
}
