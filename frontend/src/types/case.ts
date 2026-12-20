export type GameMode = 'murder' | 'theft' | 'missing_person';

export interface Suspect {
  suspect_id: string;
  name: string;
  role?: string | null;
  motive?: string | null;
  relationship?: string | null;
  motive_strength?: number | null;
  opportunity_score?: number | null;
  relationship_closeness?: number | null;
  has_access?: boolean | null;
  alibi_reliability?: number | null;
}

export interface Clue {
  clue_id: string;
  description: string;
  linked_suspect_ids: string[];
  source?: string | null;
  reliability?: string | null;
  reliability_score?: number | null;
  linked_event_ids?: string[];
  type?: string | null;
  time?: string | null;
  location?: string | null;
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

export interface MlFactor {
  feature: string;
  contribution: number;
  direction: 'suspicious' | 'clearing';
}

export interface MlRankingEntry {
  suspect_id: string;
  score: number;
  top_factors?: MlFactor[] | null;
}

export interface MlRankingResult {
  status: 'ok' | 'model not trained';
  rankings: MlRankingEntry[];
}

export interface MlVsLogicEntry {
  suspect_id: string;
  name: string;
  ml_rank: number;
  ml_score: number;
  logic_verdict: 'consistent' | 'rejected';
  rejection_reason?: string | null;
  rejection_clue_id?: string | null;
  disagrees_with_top: boolean;
}

export interface MlVsLogicResult {
  ml_status: string;
  solver_status: SolverStatus;
  top_ml_suspect_id?: string | null;
  top_ml_rejected: boolean;
  has_disagreement: boolean;
  summary: string;
  entries: MlVsLogicEntry[];
}

export interface MlMetricsResponse {
  model_available: boolean;
  model_type?: string;
  trained_at?: string;
  dataset_cases?: number;
  dataset_suspect_rows?: number;
  train_cases?: number;
  test_cases?: number;
  split_strategy?: string;
  feature_names?: string[];
  feature_weights?: Record<string, number>;
  accuracy?: number;
  precision?: number;
  recall?: number;
  f1_score?: number;
  top1_case_accuracy?: number;
  confusion_matrix?: number[][];
  template_holdout_metrics?: Record<
    string,
    {
      accuracy: number;
      precision: number;
      recall: number;
      f1_score: number;
      top1_case_accuracy: number;
    }
  >;
  limitations?: string[];
  message?: string;
}

export type SolverStatus = 'unique' | 'ambiguous' | 'unsolvable';
export type AlgorithmChoice = 'dfs' | 'bfs' | 'best_first' | 'astar';
export type SearchMode = 'first' | 'exhaustive';

export interface SearchTreeNode {
  node_id: string;
  label: string;
  depth: number;
  status: 'root' | 'explored' | 'valid' | 'rejected' | 'backtracked';
  suspect_id?: string | null;
  clue_id?: string | null;
  reason?: string | null;
  g?: number;
  h?: number;
  f?: number;
  children: SearchTreeNode[];
}

export interface SolverTraceStep {
  step: number;
  action: string;
  candidate: string;
  reason?: string;
  clue_id?: string;
  rule?: string;
  priority?: number;
  node_id?: string;
  frontier?: string[];
}

export interface SolverResult {
  status: SolverStatus;
  candidate_solutions: string[];
  states_explored: number;
  max_frontier?: number | null;
  trace: SolverTraceStep[];
  search_tree?: SearchTreeNode | null;
  runtime_ms?: number;
  algorithm?: AlgorithmChoice;
  find_first?: boolean;
}

export interface SolverCompareRow {
  key?: string;
  algorithm: string;
  status: SolverStatus;
  solutions: string[];
  states_explored: number;
  max_frontier?: number | null;
  trace_steps?: number | null;
  runtime_ms: number;
}

export interface SolverCompareResult {
  rows: SolverCompareRow[];
  table: string;
  dfs_result: SolverResult;
  bfs_result: SolverResult;
  best_first_result?: SolverResult | null;
  astar_result?: SolverResult | null;
  mode?: SearchMode;
}

export interface GraphNodePayload {
  id: string;
  type: 'suspect' | 'clue' | 'place' | 'event' | string;
  label: string;
  degree: number;
}

export interface GraphEdgePayload {
  id: string;
  source: string;
  target: string;
  type: 'points_to' | 'contradicts' | 'present_at' | 'linked_event' | string;
}

export interface CaseGraphResponse {
  nodes: GraphNodePayload[];
  edges: GraphEdgePayload[];
  stats: {
    node_count: number;
    edge_count: number;
    by_type: Record<string, number>;
  };
  shortest_path: string[];
}

export interface TheoryClueCheck {
  clue_id: string;
  description: string;
  consistent: boolean;
  rule?: string | null;
  reason?: string | null;
  reliability?: string | null;
}

export interface TheoryResult {
  suspect_id: string;
  suspect_name: string;
  verdict: 'consistent' | 'contradicted';
  consistent_clues: TheoryClueCheck[];
  contradicting_clues: TheoryClueCheck[];
  status: SolverStatus;
  trace: SolverTraceStep[];
}

export interface HistoryStateItem {
  disabled_clue_ids: string[];
  label: string;
}

export interface HistoryResponse {
  case_id: string;
  current: HistoryStateItem | null;
  current_index: number;
  can_undo: boolean;
  can_redo: boolean;
  states: HistoryStateItem[];
}

export interface WhatIfResponse {
  disabled_clue_ids: string[];
  clues_removed_count: number;
  original_status: SolverStatus;
  new_status: SolverStatus;
  original_solutions: string[];
  new_solutions: string[];
  status_changed: boolean;
  answer_changed: boolean;
  history: HistoryResponse;
}
