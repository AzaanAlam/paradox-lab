import { useState } from 'react';
import { getSolverTrace } from '../../api/caseApi';
import type { MlRankingResult, SolverResult, SolverTraceStep, Suspect } from '../../types/case';

interface SolverTabProps {
  caseId: string;
  suspects: Suspect[];
}

// Action colour mapping (dark detective theme).
const ACTION_TONES: Record<string, string> = {
  consider: 'text-parchment-300',
  reject: 'text-crimson-500',
  backtrack: 'text-brass-400',
  accept: 'text-sage-400',
};

// Real output captured from `ml.rank.rank(case_001)` trained on 60 generated theft cases.
// Replace with GET /api/cases/{caseId}/ranking once the backend route is added.
const SAMPLE_ML_RANKING: MlRankingResult = {
  status: 'ok',
  rankings: [
    { suspect_id: 's2', score: 0.9386 },
    { suspect_id: 's1', score: 0.0045 },
    { suspect_id: 's3', score: 0.0045 },
  ],
};

function actionClass(action: string): string {
  return ACTION_TONES[action] ?? 'text-parchment-300';
}

export function SolverTab({ caseId, suspects }: SolverTabProps) {
  const [result, setResult] = useState<SolverResult | null>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const nameById = new Map(suspects.map((s) => [s.suspect_id, s.name]));
  const formatSuspect = (id: string) => `${nameById.get(id) ?? id} (${id})`;

  const runSolver = async () => {
    setIsRunning(true);
    setError(null);
    try {
      setResult(await getSolverTrace(caseId));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to run the solver.');
    } finally {
      setIsRunning(false);
    }
  };

  const candidateNames = (ids: string[]) => ids.map(formatSuspect).join(', ');

  // Only show sample preview ranking for case_001 until GET /cases/{id}/ranking exists.
  const mlRanking: MlRankingResult =
    caseId === 'case_001'
      ? SAMPLE_ML_RANKING
      : { status: 'model not trained', rankings: [] };

  const topMl = mlRanking.status === 'ok' ? mlRanking.rankings[0] ?? null : null;
  const mlTopRejectedBySolver =
    result !== null &&
    topMl !== null &&
    result.trace.some((step) => step.action === 'reject' && step.candidate === topMl.suspect_id);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4 border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier">
        <div>
          <p className="font-mono text-xs uppercase tracking-wider text-crimson-500">
            Warning: running the solver reveals the answer.
          </p>
          <p className="mt-1 font-mono text-[11px] uppercase tracking-wider text-parchment-300/75">
            AI Lab // DFS + Backtracking vs. ML Ranking
          </p>
        </div>
        <button
          type="button"
          onClick={runSolver}
          disabled={isRunning}
          className="border-2 border-brass-300/70 bg-gradient-to-b from-brass-400 to-brass-700 px-4 py-2 font-mono text-xs font-bold uppercase tracking-wider text-espresso-950 shadow-brassBtn transition hover:brightness-110 active:translate-y-px disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isRunning ? 'Running...' : 'Run solver'}
        </button>
      </div>

      {error && (
        <div
          role="alert"
          className="border-2 border-crimson-500 bg-crimson-900/40 px-4 py-3 font-mono text-xs text-parchment-100"
        >
          [ERROR] {error}
        </div>
      )}

      {/* Side-by-side Solver + ML Ranking panels */}
      <div className="grid gap-5 lg:grid-cols-2">
        {/* Left: Logic Solver panel */}
        <section
          aria-label="Solver result"
          className="space-y-4 border-2 border-wood-500 bg-espresso-800/60 p-5 shadow-dossier"
        >
          <div className="border-b border-wood-600 pb-2">
            <h2 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
              Logic Solver (DFS + Backtracking)
            </h2>
          </div>

          {result ? (
            <>
              <div className="grid gap-3 sm:grid-cols-3">
                <div className="border border-wood-500 bg-espresso-900 p-3">
                  <p className="font-mono text-[10px] uppercase tracking-widest text-parchment-300">
                    Status
                  </p>
                  <p className="mt-1 text-base font-extrabold uppercase text-brass-300">
                    {result.status}
                  </p>
                </div>
                <div className="border border-wood-500 bg-espresso-900 p-3">
                  <p className="font-mono text-[10px] uppercase tracking-widest text-parchment-300">
                    Candidates
                  </p>
                  <p className="mt-1 text-sm font-extrabold text-parchment-100">
                    {result.candidate_solutions.length > 0
                      ? candidateNames(result.candidate_solutions)
                      : 'none'}
                  </p>
                </div>
                <div className="border border-wood-500 bg-espresso-900 p-3">
                  <p className="font-mono text-[10px] uppercase tracking-widest text-parchment-300">
                    States
                  </p>
                  <p className="mt-1 text-base font-extrabold text-parchment-100">
                    {result.states_explored}
                  </p>
                </div>
              </div>

              {result.runtime_ms !== undefined && (
                <p className="font-mono text-xs uppercase tracking-wider text-parchment-300/75">
                  Runtime: {result.runtime_ms} ms
                </p>
              )}

              <ol className="space-y-2">
                {result.trace.map((step: SolverTraceStep) => (
                  <li
                    key={step.step}
                    className="flex flex-wrap items-center gap-2 border border-wood-600 bg-espresso-900/80 px-3 py-2"
                  >
                    <span className="w-7 shrink-0 font-mono text-xs font-bold text-parchment-300">
                      #{step.step}
                    </span>
                    <span
                      className={`w-20 shrink-0 font-mono text-xs font-bold uppercase tracking-wider ${actionClass(step.action)}`}
                    >
                      {step.action}
                    </span>
                    <span className="font-mono text-xs text-parchment-100">
                      {formatSuspect(step.candidate)}
                    </span>
                    {step.reason && (
                      <span className="w-full font-mono text-[11px] text-parchment-300/75">
                        {step.reason}
                      </span>
                    )}
                  </li>
                ))}
              </ol>
            </>
          ) : (
            <div className="border-2 border-dashed border-wood-500 bg-espresso-900/60 p-6 text-center font-mono text-xs uppercase tracking-wider text-parchment-300">
              Press &ldquo;Run solver&rdquo; to reveal the solver&apos;s reasoning.
            </div>
          )}
        </section>

        {/* Right: ML Ranking panel */}
        <section
          aria-label="ML ranking"
          className="space-y-4 border-2 border-wood-500 bg-espresso-800/60 p-5 shadow-dossier"
        >
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-wood-600 pb-2">
            <h2 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
              ML Suspect Ranking
            </h2>
            <span className="border border-brass-500/60 bg-brass-500/15 px-2 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider text-brass-300">
              Model estimate, not proof
            </span>
          </div>

          {mlRanking.status === 'model not trained' ? (
            <div className="border-2 border-dashed border-wood-500 bg-espresso-900/60 p-6 text-center font-mono text-xs text-parchment-300">
              Status: <strong className="text-brass-300">model not trained</strong>
            </div>
          ) : (
            <>
              <p className="font-mono text-[11px] text-parchment-300/80">
                Sample preview from <code>ml.rank.rank()</code> (pending{' '}
                <code>GET /cases/{caseId}/ranking</code>). Each score is a{' '}
                <strong>model estimate, not proof</strong>.
              </p>

              {/* Visible disagreement callout when solver rejects ML's #1 suspect */}
              {result && topMl && mlTopRejectedBySolver && (
                <div
                  role="alert"
                  className="border-2 border-crimson-400 bg-crimson-900/40 p-3 font-mono text-xs text-parchment-100"
                >
                  <strong className="uppercase tracking-wider text-crimson-400">
                    Disagreement:
                  </strong>{' '}
                  ML&apos;s top suspect <strong>{formatSuspect(topMl.suspect_id)}</strong> was{' '}
                  <strong>rejected</strong> by the logic solver.
                </div>
              )}

              {result && topMl && !mlTopRejectedBySolver && (
                <div className="border border-sage-400/70 bg-sage-500/15 p-3 font-mono text-xs text-sage-400">
                  Agreement: ML&apos;s top suspect <strong>{formatSuspect(topMl.suspect_id)}</strong>{' '}
                  survived the logic solver.
                </div>
              )}

              <ul className="space-y-3">
                {mlRanking.rankings.map((entry, idx) => {
                  const pct = Math.round(entry.score * 100);
                  const rejected =
                    result?.trace.some(
                      (step) => step.action === 'reject' && step.candidate === entry.suspect_id,
                    ) ?? false;

                  return (
                    <li
                      key={entry.suspect_id}
                      className={`border p-3.5 ${
                        idx === 0
                          ? 'border-brass-400 bg-espresso-900'
                          : 'border-wood-600 bg-espresso-900/75'
                      }`}
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2 font-mono text-xs">
                        <span className="font-bold text-parchment-100">
                          #{idx + 1} {formatSuspect(entry.suspect_id)}
                        </span>
                        <span className="flex items-center gap-2">
                          {rejected && (
                            <span className="border border-crimson-500 bg-crimson-900/40 px-1.5 py-0.5 text-[10px] font-bold uppercase text-crimson-400">
                              Rejected by solver
                            </span>
                          )}
                          <span className="font-black text-brass-300">{pct}%</span>
                        </span>
                      </div>

                      <div className="mt-2 h-2 w-full border border-wood-600 bg-espresso-950">
                        <div
                          className={`h-full ${rejected ? 'bg-crimson-500' : idx === 0 ? 'bg-brass-400' : 'bg-wood-400'}`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>

                      <p className="mt-1.5 font-mono text-[10px] uppercase tracking-wider text-parchment-300/65">
                        Model estimate, not proof
                      </p>
                    </li>
                  );
                })}
              </ul>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
