import type { AccusationResult, CaseData, SolverResult } from '../types/case';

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
 * Creates or opens a new investigation case.
 * The backend has no create endpoint yet, so this just opens the sample case.
 */
export async function createNewCase(): Promise<CaseData> {
  return fetchCase('case_001');
}

/**
 * Loads the full (unsanitized) solver trace for a case.
 * Maps to GET http://localhost:8000/cases/{caseId}/solver-trace-full through the proxy.
 */
export async function getSolverTrace(caseId: string): Promise<SolverResult> {
  return requestJson<SolverResult>(
    `${PROXY_BASE}/cases/${encodeURIComponent(caseId)}/solver-trace-full`,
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
