import { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { compareSolvers } from '../../api/caseApi';
import type { SolverCompareRow } from '../../types/case';

interface ChartsTabProps {
  caseId: string;
}

// Real cross-template metrics printed by `python ml/train.py` across 90 generated cases
// (30 theft + 30 missing_person + 30 murder; 446 suspect rows, by_template: train=300, test=146).
const ML_METRICS_DATA = [
  { metric: 'Accuracy', score: 1.0 },
  { metric: 'F1 Score', score: 1.0 },
];

const TOOLTIP_STYLE = {
  backgroundColor: '#1b120e',
  border: '1px solid #d99b38',
  color: '#f6e7c8',
  fontFamily: 'monospace',
  fontSize: 12,
};

export function ChartsTab({ caseId }: ChartsTabProps) {
  const [rows, setRows] = useState<SolverCompareRow[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setError(null);

    compareSolvers(caseId)
      .then((data) => {
        if (active) setRows(data.rows);
      })
      .catch((err) => {
        if (active) {
          setError(err instanceof Error ? err.message : 'Failed to load comparison data.');
        }
      });

    return () => {
      active = false;
    };
  }, [caseId]);

  return (
    <div className="space-y-5">
      <div className="border-2 border-brass-500/60 bg-espresso-800/90 px-4 py-3 font-mono text-xs text-parchment-200">
        <strong className="text-brass-300">LIVE BENCHMARK:</strong> Solver bars come live from{' '}
        <code className="text-brass-300">GET /cases/{caseId}/compare</code>. ML bars show{' '}
        <code className="text-brass-300">ml/train.py</code> across 90 cases (theft, missing_person,
        murder; 446 rows, <code className="text-brass-300">by_template</code> split: train=300,
        test=146).
      </div>

      {error && (
        <div
          role="alert"
          className="border-2 border-crimson-500 bg-crimson-900/40 px-4 py-3 font-mono text-xs text-parchment-100"
        >
          [ERROR] {error}
        </div>
      )}

      <div className="grid gap-5 lg:grid-cols-2">
        <section
          aria-label="Solver runtime comparison chart"
          className="border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier"
        >
          <p className="font-mono text-[10px] uppercase tracking-widest text-parchment-300">
            compare_dfs_bfs() // {caseId}
          </p>
          <h2 className="mt-1 text-lg font-black text-parchment-100">Solver Avg Runtime (ms)</h2>

          <div className="mt-4 h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={rows} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
                <CartesianGrid stroke="#4a2c1d" strokeDasharray="3 3" />
                <XAxis dataKey="algorithm" stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
                <YAxis stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
                <Tooltip contentStyle={TOOLTIP_STYLE} />
                <Bar dataKey="runtime_ms" name="Runtime (ms)" fill="#d99b38" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section
          aria-label="Solver states explored chart"
          className="border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier"
        >
          <p className="font-mono text-[10px] uppercase tracking-widest text-parchment-300">
            compare_dfs_bfs() // {caseId}
          </p>
          <h2 className="mt-1 text-lg font-black text-parchment-100">Solver States Explored</h2>

          <div className="mt-4 h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={rows} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
                <CartesianGrid stroke="#4a2c1d" strokeDasharray="3 3" />
                <XAxis dataKey="algorithm" stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
                <YAxis stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} allowDecimals={false} />
                <Tooltip contentStyle={TOOLTIP_STYLE} />
                <Bar dataKey="states_explored" name="States Explored" fill="#6ba362" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      <section
        aria-label="ML metrics chart"
        className="border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier"
      >
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <p className="font-mono text-[10px] uppercase tracking-widest text-parchment-300">
              Logistic Regression // seed=42 // n=446 rows (90 cases, by_template split)
            </p>
            <h2 className="mt-1 text-lg font-black text-parchment-100">ML Evaluation Metrics</h2>
          </div>
          <span className="border border-sage-400 bg-sage-500/20 px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider text-sage-400">
            3 Templates
          </span>
        </div>

        <div className="mt-4 h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={ML_METRICS_DATA} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
              <CartesianGrid stroke="#4a2c1d" strokeDasharray="3 3" />
              <XAxis dataKey="metric" stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
              <YAxis domain={[0, 1]} stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
              <Tooltip contentStyle={TOOLTIP_STYLE} />
              <Bar dataKey="score" name="Score" fill="#d64c3c" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>
    </div>
  );
}
