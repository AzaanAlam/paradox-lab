export type GameMode = 'murder' | 'theft' | 'missing_person';

export interface Suspect {
  suspect_id: string;
  name: string;
}

export interface Clue {
  clue_id: string;
  description: string;
  linked_suspect_ids: string[];
  source?: string;
  reliability?: string;
}

export interface TimelineEvent {
  event_id: string;
  time: string;
  description: string;
  location: string;
}

export interface CaseData {
  case_id: string;
  title: string;
  suspects: Suspect[];
  clues: Clue[];
  timeline: TimelineEvent[];
}

export interface CaseSummary {
  case_id: string;
  title: string;
  template: string;
  difficulty: string;
}

export interface AccusationResult {
  correct: boolean;
  culprit_id: string;
  culprit_name?: string;
  accused_id?: string;
  key_clues?: Clue[];
  explanation?: string | null;
  solver_status?: SolverStatus;
}

export interface MlRankingEntry {
  suspect_id: string;
  score: number;
}

export interface MlRankingResult {
  status: 'ok' | 'model not trained';
  rankings: MlRankingEntry[];
}

export type SolverStatus = 'unique' | 'ambiguous' | 'unsolvable';

export interface SolverTraceStep {
  step: number;
  action: string;
  candidate: string;
  reason?: string;
  clue_id?: string;
  rule?: string;
}

export interface SolverResult {
  status: SolverStatus;
  candidate_solutions: string[];
  states_explored: number;
  trace: SolverTraceStep[];
  runtime_ms?: number;
  algorithm?: 'dfs' | 'bfs';
}

export interface SolverCompareRow {
  algorithm: string;
  status: SolverStatus;
  solutions: string[];
  states_explored: number;
  runtime_ms: number;
}

export interface SolverCompareResult {
  rows: SolverCompareRow[];
  table: string;
  dfs_result: SolverResult;
  bfs_result: SolverResult;
}
