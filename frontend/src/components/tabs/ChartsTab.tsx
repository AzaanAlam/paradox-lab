import { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { compareSolvers, fetchMlMetrics } from '../../api/caseApi';
import type { MlMetricsResponse, SearchMode, SolverCompareRow } from '../../types/case';

interface ChartsTabProps {
  caseId: string;
}

const TOOLTIP_STYLE = {
  backgroundColor: '#1b120e',
  border: '1px solid #d99b38',
  color: '#f6e7c8',
  fontFamily: 'monospace',
  fontSize: 12,
};

export function ChartsTab({ caseId }: ChartsTabProps) {
  const [mode, setMode] = useState<SearchMode>('first');
  const [rows, setRows] = useState<SolverCompareRow[]>([]);
  const [metrics, setMetrics] = useState<MlMetricsResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setError(null);
    Promise.all([compareSolvers(caseId, mode), fetchMlMetrics()])
      .then(([comp, ml]) => {
        if (!active) return;
        setRows(comp.rows);
        setMetrics(ml);
      })
      .catch((err) => {
        if (active) {
          setError(err instanceof Error ? err.message : 'Failed to load metrics.');
        }
      });
    return () => {
      active = false;
    };
  }, [caseId, mode]);

  const mlScoreBars =
    metrics?.model_available
      ? [
          { metric: 'Accuracy', score: metrics.accuracy ?? 0 },
          { metric: 'Precision', score: metrics.precision ?? 0 },
          { metric: 'Recall', score: metrics.recall ?? 0 },
          { metric: 'F1 Score', score: metrics.f1_score ?? 0 },
          { metric: 'Top-1 Case', score: metrics.top1_case_accuracy ?? 0 },
        ]
      : [];

  const weightBars = metrics?.feature_weights
    ? Object.entries(metrics.feature_weights)
        .map(([feature, weight]) => ({
          feature: feature.replace(/_/g, ' '),
          weight,
        }))
        .sort((a, b) => Math.abs(b.weight) - Math.abs(a.weight))
    : [];

  const holdoutBars = metrics?.template_holdout_metrics
    ? Object.entries(metrics.template_holdout_metrics).map(([tpl, data]) => ({
        template: tpl.replace(/_/g, ' '),
        accuracy: data.accuracy,
        f1: data.f1_score,
        precision: data.precision,
      }))
    : [];

  const cm = metrics?.confusion_matrix;

  return (
    <div className="animate-page-in space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 border-2 border-brass-500/60 bg-espresso-800 px-4 py-2.5 font-mono text-xs text-parchment-200">
        <span>
          <strong className="text-brass-300">LIVE METRICS:</strong> All solver &amp; ML numbers come
          straight from the backend (zero hardcoded values).
        </span>
        <select
          value={mode}
          onChange={(e) => setMode(e.target.value as SearchMode)}
          className="border border-wood-500 bg-espresso-900 px-2.5 py-1 text-xs font-bold text-brass-300"
        >
          <option value="first">Mode: Find First</option>
          <option value="exhaustive">Mode: Exhaustive</option>
        </select>
      </div>

      {error && (
        <div role="alert" className="border-2 border-rose-500 bg-rose-950/50 p-3 font-mono text-xs text-rose-200">
          [ERROR] {error}
        </div>
      )}

      {/* Solver comparison charts */}
      <div className="grid gap-4 lg:grid-cols-2">
        <section className="border-2 border-wood-500 bg-espresso-800 p-4 shadow-dossier">
          <h3 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
            States Explored (4 Algorithms)
          </h3>
          <div className="mt-3 h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={rows} margin={{ top: 8, right: 12, left: -8, bottom: 8 }}>
                <CartesianGrid stroke="#4a2c1d" strokeDasharray="3 3" />
                <XAxis dataKey="key" stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
                <YAxis stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} allowDecimals={false} />
                <Tooltip contentStyle={TOOLTIP_STYLE} />
                <Bar dataKey="states_explored" name="States Explored">
                  {rows.map((row) => (
                    <Cell
                      key={row.algorithm}
                      fill={row.key === 'astar' || row.key === 'best_first' ? '#8b5cf6' : '#6ba362'}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="border-2 border-wood-500 bg-espresso-800 p-4 shadow-dossier">
          <h3 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
            Avg Runtime (ms)
          </h3>
          <div className="mt-3 h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={rows} margin={{ top: 8, right: 12, left: -8, bottom: 8 }}>
                <CartesianGrid stroke="#4a2c1d" strokeDasharray="3 3" />
                <XAxis dataKey="key" stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
                <YAxis stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
                <Tooltip contentStyle={TOOLTIP_STYLE} />
                <Bar dataKey="runtime_ms" name="Runtime (ms)" fill="#d99b38" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      {/* Live ML Evaluation Metrics */}
      <section className="border-2 border-wood-500 bg-espresso-800 p-4 shadow-dossier">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
              ML Evaluation Metrics (GET /ml/metrics)
            </h3>
            {metrics?.model_available && (
              <p className="font-mono text-[10px] text-parchment-300/75">
                {metrics.dataset_cases} cases · {metrics.dataset_suspect_rows} suspect rows ·{' '}
                {metrics.split_strategy}
              </p>
            )}
          </div>
          {metrics?.model_available && (
            <span className="border border-sage-400 bg-sage-500/20 px-2 py-0.5 font-mono text-[10px] font-bold uppercase text-sage-400">
              Leak-Free Features
            </span>
          )}
        </div>

        {!metrics ? (
          <p className="mt-3 font-mono text-xs text-parchment-300">Loading ML metrics...</p>
        ) : !metrics.model_available ? (
          <p className="mt-3 font-mono text-xs text-amber-300">
            {metrics.message || 'Model not trained yet. Run `python ml/train.py`.'}
          </p>
        ) : (
          <div className="mt-4 grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
            <div className="h-56 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={mlScoreBars} margin={{ top: 8, right: 12, left: -8, bottom: 8 }}>
                  <CartesianGrid stroke="#4a2c1d" strokeDasharray="3 3" />
                  <XAxis dataKey="metric" stroke="#dfcba9" tick={{ fontSize: 10, fontFamily: 'monospace' }} />
                  <YAxis domain={[0, 1]} stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
                  <Tooltip contentStyle={TOOLTIP_STYLE} />
                  <Bar dataKey="score" name="Score" fill="#d64c3c" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            {cm && (
              <div className="border border-wood-600 bg-espresso-900 p-3 font-mono text-xs">
                <p className="mb-2 text-[11px] font-bold uppercase text-brass-300">
                  Confusion Matrix (Test Set)
                </p>
                <div className="grid grid-cols-3 gap-1.5 text-center text-[11px]">
                  <div />
                  <div className="text-parchment-300">Pred Innocent</div>
                  <div className="text-parchment-300">Pred Culprit</div>

                  <div className="flex items-center justify-end pr-1 text-parchment-300">
                    True Innocent
                  </div>
                  <div className="border border-emerald-500/60 bg-emerald-500/15 py-3 font-black text-emerald-300">
                    {cm[0]?.[0] ?? 0} (TN)
                  </div>
                  <div className="border border-rose-500/60 bg-rose-500/15 py-3 font-black text-rose-300">
                    {cm[0]?.[1] ?? 0} (FP)
                  </div>

                  <div className="flex items-center justify-end pr-1 text-parchment-300">
                    True Culprit
                  </div>
                  <div className="border border-amber-500/60 bg-amber-500/15 py-3 font-black text-amber-300">
                    {cm[1]?.[0] ?? 0} (FN)
                  </div>
                  <div className="border border-emerald-500/60 bg-emerald-500/15 py-3 font-black text-emerald-300">
                    {cm[1]?.[1] ?? 0} (TP)
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </section>

      {/* Feature Weights + Template Holdout */}
      {metrics?.model_available && (
        <div className="grid gap-4 lg:grid-cols-2">
          <section className="border-2 border-wood-500 bg-espresso-800 p-4 shadow-dossier">
            <h3 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
              Logistic Regression Weights
            </h3>
            <div className="mt-3 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={weightBars} layout="vertical" margin={{ top: 4, right: 16, left: 40, bottom: 4 }}>
                  <CartesianGrid stroke="#4a2c1d" strokeDasharray="3 3" />
                  <XAxis type="number" stroke="#dfcba9" tick={{ fontSize: 10, fontFamily: 'monospace' }} />
                  <YAxis type="category" dataKey="feature" width={115} stroke="#dfcba9" tick={{ fontSize: 9, fontFamily: 'monospace' }} />
                  <ReferenceLine x={0} stroke="#dfcba9" />
                  <Tooltip contentStyle={TOOLTIP_STYLE} />
                  <Bar dataKey="weight" name="Weight">
                    {weightBars.map((entry) => (
                      <Cell key={entry.feature} fill={entry.weight >= 0 ? '#d64c3c' : '#6ba362'} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>

          <section className="border-2 border-wood-500 bg-espresso-800 p-4 shadow-dossier">
            <h3 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
              Leave-One-Template-Out Validation
            </h3>
            <div className="mt-3 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={holdoutBars} margin={{ top: 8, right: 12, left: -8, bottom: 8 }}>
                  <CartesianGrid stroke="#4a2c1d" strokeDasharray="3 3" />
                  <XAxis dataKey="template" stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
                  <YAxis domain={[0, 1]} stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
                  <Tooltip contentStyle={TOOLTIP_STYLE} />
                  <Bar dataKey="accuracy" name="Accuracy" fill="#6ba362" />
                  <Bar dataKey="precision" name="Precision" fill="#d99b38" />
                  <Bar dataKey="f1" name="F1" fill="#8b5cf6" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
