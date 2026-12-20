import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

// Real output captured from `solver.compare_dfs_bfs(shared/example_case_public.json)`.
const SOLVER_COMPARISON_DATA = [
  { algorithm: 'DFS (Stack)', states_explored: 7, runtime_ms: 0.0798 },
  { algorithm: 'BFS (Queue)', states_explored: 7, runtime_ms: 0.085 },
];

// Real held-out metrics printed by `python ml/train.py` on 60 generated theft cases
// (297 suspect rows, disjoint by_case split: train=224, test=73, seed=42).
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

export function ChartsTab() {
  return (
    <div className="space-y-5">
      <div className="border-2 border-brass-500/60 bg-espresso-800/90 px-4 py-3 font-mono text-xs text-parchment-200">
        <strong className="text-brass-300">REAL BENCHMARK SNAPSHOT:</strong> Solver bars come from{' '}
        <code className="text-brass-300">solver.compare_dfs_bfs()</code> on{' '}
        <code className="text-brass-300">case_001</code>. ML bars show{' '}
        <code className="text-brass-300">ml/train.py</code> on 60 generated theft cases (297
        suspect rows, disjoint <code className="text-brass-300">by_case</code> split: train=224,
        test=73).
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        {/* Solver runtime comparison */}
        <section
          aria-label="Solver runtime comparison chart"
          className="border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier"
        >
          <p className="font-mono text-[10px] uppercase tracking-widest text-parchment-300">
            compare_dfs_bfs() // case_001
          </p>
          <h2 className="mt-1 text-lg font-black text-parchment-100">Solver Avg Runtime (ms)</h2>

          <div className="mt-4 h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={SOLVER_COMPARISON_DATA} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
                <CartesianGrid stroke="#4a2c1d" strokeDasharray="3 3" />
                <XAxis dataKey="algorithm" stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
                <YAxis stroke="#dfcba9" tick={{ fontSize: 11, fontFamily: 'monospace' }} />
                <Tooltip contentStyle={TOOLTIP_STYLE} />
                <Bar dataKey="runtime_ms" name="Runtime (ms)" fill="#d99b38" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        {/* Solver states explored comparison */}
        <section
          aria-label="Solver states explored chart"
          className="border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier"
        >
          <p className="font-mono text-[10px] uppercase tracking-widest text-parchment-300">
            compare_dfs_bfs() // case_001
          </p>
          <h2 className="mt-1 text-lg font-black text-parchment-100">Solver States Explored</h2>

          <div className="mt-4 h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={SOLVER_COMPARISON_DATA} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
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

      {/* ML metrics */}
      <section
        aria-label="ML metrics chart"
        className="border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier"
      >
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <p className="font-mono text-[10px] uppercase tracking-widest text-parchment-300">
              Logistic Regression // seed=42 // n=297 rows (60 theft cases, by_case split)
            </p>
            <h2 className="mt-1 text-lg font-black text-parchment-100">ML Evaluation Metrics</h2>
          </div>
          <span className="border border-brass-500 bg-brass-500/15 px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider text-brass-300">
            Theft Template Only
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
