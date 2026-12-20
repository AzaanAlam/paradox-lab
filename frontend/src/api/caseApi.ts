import type {
  AccusationResult,
  AlgorithmChoice,
  CaseData,
  CaseGraphResponse,
  CaseSummary,
  HistoryResponse,
  MlMetricsResponse,
  MlRankingResult,
  MlVsLogicResult,
  SearchMode,
  SolverCompareResult,
  SolverResult,
  TheoryResult,
  WhatIfResponse,
} from '../types/case';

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

export async function fetchCase(caseId = 'case_001'): Promise<CaseData> {
  return requestJson<CaseData>(`${PROXY_BASE}/cases/${encodeURIComponent(caseId)}`);
}

export async function listCases(): Promise<CaseSummary[]> {
  return requestJson<CaseSummary[]>(`${PROXY_BASE}/cases`);
}

export async function createNewCase(
  template = 'theft',
  difficulty = 'easy',
): Promise<CaseData> {
  return requestJson<CaseData>(`${PROXY_BASE}/cases`, {
    method: 'POST',
    body: JSON.stringify({ template, difficulty }),
  });
}

export async function getSolverTrace(
  caseId: string,
  algorithm: AlgorithmChoice = 'dfs',
  mode: SearchMode = 'first',
): Promise<SolverResult> {
  return requestJson<SolverResult>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/solver-trace-full?algorithm=${encodeURIComponent(algorithm)}&mode=${encodeURIComponent(mode)}`,
  );
}

export async function compareSolvers(
  caseId: string,
  mode: SearchMode = 'first',
): Promise<SolverCompareResult> {
  return requestJson<SolverCompareResult>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/compare?mode=${encodeURIComponent(mode)}`,
  );
}

export async function fetchRanking(caseId: string): Promise<MlRankingResult> {
  return requestJson<MlRankingResult>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/ranking`,
  );
}

export async function fetchMlVsLogic(caseId: string): Promise<MlVsLogicResult> {
  return requestJson<MlVsLogicResult>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/ml-vs-logic`,
  );
}

export async function fetchMlMetrics(): Promise<MlMetricsResponse> {
  return requestJson<MlMetricsResponse>(`${PROXY_BASE}/ml/metrics`);
}

export async function fetchCaseGraph(
  caseId: string,
  fromNode?: string,
  toNode?: string,
): Promise<CaseGraphResponse> {
  const params = new URLSearchParams();
  if (fromNode && toNode) {
    params.set('from_node', fromNode);
    params.set('to_node', toNode);
  }
  const qs = params.toString() ? `?${params.toString()}` : '';
  return requestJson<CaseGraphResponse>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/graph${qs}`,
  );
}

export async function testTheory(
  caseId: string,
  suspectId: string,
  linkedClueIds?: string[],
): Promise<TheoryResult> {
  return requestJson<TheoryResult>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/test-theory`,
    {
      method: 'POST',
      body: JSON.stringify({
        suspect_id: suspectId,
        linked_clue_ids: linkedClueIds ?? null,
      }),
    },
  );
}

export async function runWhatIf(
  caseId: string,
  disabledClueIds: string[],
  algorithm: AlgorithmChoice = 'dfs',
  findFirst = false,
): Promise<WhatIfResponse> {
  return requestJson<WhatIfResponse>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/what-if`,
    {
      method: 'POST',
      body: JSON.stringify({
        disabled_clue_ids: disabledClueIds,
        algorithm,
        find_first: findFirst,
      }),
    },
  );
}

export async function undoWhatIf(caseId: string): Promise<HistoryResponse> {
  return requestJson<HistoryResponse>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/history/undo`,
    { method: 'POST' },
  );
}

export async function redoWhatIf(caseId: string): Promise<HistoryResponse> {
  return requestJson<HistoryResponse>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/history/redo`,
    { method: 'POST' },
  );
}

export async function accuseSuspect(caseId: string, suspectId: string): Promise<AccusationResult> {
  return requestJson<AccusationResult>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/accuse`,
    {
      method: 'POST',
      body: JSON.stringify({ suspect_id: suspectId }),
    },
  );
}
