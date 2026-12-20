export type GameMode = 'murder' | 'theft' | 'missing_person';

export type Difficulty = 'easy' | 'medium' | 'hard';

export interface Suspect {
  suspect_id: string;
  name: string;
}

export interface Clue {
  clue_id: string;
  description: string;
  linked_suspect_ids: string[];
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
  mode?: GameMode;
  suspects: Suspect[];
  clues: Clue[];
  timeline: TimelineEvent[];
}

export type SolverStatus = 'unique' | 'ambiguous' | 'unsolvable';

export interface SolverTraceStep {
  step: number;
  action: string;
  candidate: string;
  reason?: string;
}

export interface SolverResult {
  status: SolverStatus;
  candidate_solutions: string[];
  states_explored: number;
  trace: SolverTraceStep[];
}
