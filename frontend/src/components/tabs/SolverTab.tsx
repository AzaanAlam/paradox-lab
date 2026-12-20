import { useState } from 'react';
import { getSolverTrace } from '../../api/caseApi';
import type { SolverResult, SolverTraceStep, Suspect } from '../../types/case';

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

function actionClass(action: string): string {
  return ACTION_TONES[action] ?? 'text-parchment-300';
}

export function SolverTab({ caseId, suspects }: SolverTabProps) {
  const [result, setResult] = useState<SolverResult | null>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const nameById = new Map(suspects.map((s) => [s.suspect_id, s.name]));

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

  const candidateNames = (ids: string[]) =>
    ids.map((id) => `${nameById.get(id) ?? id} (${id})`).join(', ');

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4 border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier">
        <div>
          <p className="font-mono text-xs uppercase tracking-wider text-crimson-500">
            Warning: running the solver reveals the answer.
          </p>
          <p className="mt-1 font-mono text-[11px] uppercase tracking-wider text-parchment-300/75">
            AI Lab // DFS + Backtracking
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

      {result && (
        <>
          {/* Summary */}
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="border-2 border-wood-500 bg-espresso-800 p-4 shadow-dossier">
              <p className="font-mono text-[11px] uppercase tracking-widest text-parchment-300">
                Status
              </p>
              <p className="mt-1 text-lg font-extrabold uppercase text-brass-300">
                {result.status}
              </p>
            </div>
            <div className="border-2 border-wood-500 bg-espresso-800 p-4 shadow-dossier">
              <p className="font-mono text-[11px] uppercase tracking-widest text-parchment-300">
                Candidate Solutions
              </p>
              <p className="mt-1 text-lg font-extrabold text-parchment-100">
                {result.candidate_solutions.length > 0
                  ? candidateNames(result.candidate_solutions)
                  : 'none'}
              </p>
            </div>
            <div className="border-2 border-wood-500 bg-espresso-800 p-4 shadow-dossier">
              <p className="font-mono text-[11px] uppercase tracking-widest text-parchment-300">
                States Explored
              </p>
              <p className="mt-1 text-lg font-extrabold text-parchment-100">
                {result.states_explored}
              </p>
            </div>
          </div>

          {result.runtime_ms !== undefined && (
            <p className="font-mono text-xs uppercase tracking-wider text-parchment-300/75">
              Runtime: {result.runtime_ms} ms
            </p>
          )}

          {/* Trace */}
          <ol className="space-y-2.5">
            {result.trace.map((step: SolverTraceStep) => (
              <li
                key={step.step}
                className="flex flex-wrap items-center gap-3 border border-wood-600 bg-espresso-800/80 px-4 py-2.5"
              >
                <span className="w-8 shrink-0 font-mono text-xs font-bold text-parchment-300">
                  #{step.step}
                </span>
                <span
                  className={`w-24 shrink-0 font-mono text-xs font-bold uppercase tracking-wider ${actionClass(step.action)}`}
                >
                  {step.action}
                </span>
                <span className="font-mono text-sm text-parchment-100">
                  {nameById.get(step.candidate) ?? step.candidate} ({step.candidate})
                </span>
                {step.reason && (
                  <span className="ml-auto font-mono text-xs text-parchment-300/75">
                    {step.reason}
                  </span>
                )}
              </li>
            ))}
          </ol>
        </>
      )}

      {!result && !error && (
        <div className="border-2 border-dashed border-wood-500 bg-espresso-800/80 p-8 text-center font-mono text-xs uppercase tracking-wider text-parchment-300">
          Press &ldquo;Run solver&rdquo; to reveal the solver&apos;s reasoning.
        </div>
      )}
    </div>
  );
}
