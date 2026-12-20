import type {
  AccusationResult,
  CaseData,
  CaseSummary,
  MlRankingResult,
  SolverCompareResult,
  SolverResult,
} from '../types/case';

// The backend URL lives in one place: VITE_API_URL (default http://localhost:8000),
// which the Vite dev server uses as the proxy target in vite.config.ts.
// Here we call the proxy with a relative path so the browser never makes a
// cross-origin request (avoiding CORS).
const PROXY_BASE = '/api';

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(url, {
      headers: {
        'Content-Type': 'application/json',
        ...init?.headers,
      },
      ...init,
    });
  } catch {
    throw new Error('Cannot reach backend, is it running on port 8000?');
  }

  if (!response.ok) {
    throw new Error(`Request failed (${response.status} ${response.statusText}) for ${url}`);
  }

  return (await response.json()) as T;
}

/**
 * Loads a case by ID from the backend.
 * Maps to GET http://localhost:8000/cases/{caseId} through the proxy.
 */
export async function fetchCase(caseId = 'case_001'): Promise<CaseData> {
  return requestJson<CaseData>(`${PROXY_BASE}/cases/${encodeURIComponent(caseId)}`);
}

/**
 * Lists all cases currently stored in the backend archive.
 * Maps to GET http://localhost:8000/cases through the proxy.
 */
export async function listCases(): Promise<CaseSummary[]> {
  return requestJson<CaseSummary[]>(`${PROXY_BASE}/cases`);
}

/**
 * Generates and opens a new investigation case.
 * Maps to POST http://localhost:8000/cases through the proxy.
 */
export async function createNewCase(
  template = 'theft',
  difficulty = 'easy',
): Promise<CaseData> {
  return requestJson<CaseData>(`${PROXY_BASE}/cases`, {
    method: 'POST',
    body: JSON.stringify({ template, difficulty }),
  });
}

/**
 * Loads the full (unsanitized) solver trace for a case using DFS or BFS.
 * Maps to GET http://localhost:8000/cases/{caseId}/solver-trace-full?algorithm={algorithm}.
 */
export async function getSolverTrace(
  caseId: string,
  algorithm: 'dfs' | 'bfs' = 'dfs',
): Promise<SolverResult> {
  return requestJson<SolverResult>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/solver-trace-full?algorithm=${encodeURIComponent(algorithm)}`,
  );
}

/**
 * Compares DFS (Stack) and BFS (Queue) on the active case.
 * Maps to GET http://localhost:8000/cases/{caseId}/compare.
 */
export async function compareSolvers(caseId: string): Promise<SolverCompareResult> {
  return requestJson<SolverCompareResult>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/compare`,
  );
}

/**
 * Fetches live ML suspect ranking computed from public case fields only.
 * Maps to GET http://localhost:8000/cases/{caseId}/ranking.
 */
export async function fetchRanking(caseId: string): Promise<MlRankingResult> {
  return requestJson<MlRankingResult>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/ranking`,
  );
}

/**
 * Accuses a suspect and returns whether it was correct, plus the culprit.
 * Maps to POST http://localhost:8000/cases/{caseId}/accuse through the proxy.
 */
export async function accuseSuspect(caseId: string, suspectId: string): Promise<AccusationResult> {
  return requestJson<AccusationResult>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/accuse`,
    {
      method: 'POST',
      body: JSON.stringify({ suspect_id: suspectId }),
    },
  );
}
