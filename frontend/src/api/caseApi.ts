import type { CaseData, Difficulty, GameMode, SolverResult } from '../types/case';

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? '').trim().replace(/\/+$/, '');
const LOCAL_SAMPLE_CASE_URL = '/example_case_public.json';

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...init?.headers,
    },
    ...init,
  });

  if (!response.ok) {
    throw new Error(`Request failed (${response.status} ${response.statusText}) for ${url}`);
  }

  return (await response.json()) as T;
}

/**
 * Loads a case by ID.
 * When VITE_API_BASE_URL is unset, reads the static public sample file.
 * When Azaan's backend is connected, hits GET {API_BASE_URL}/cases/{caseId}.
 */
export async function fetchCase(caseId = 'case_001'): Promise<CaseData> {
  if (!API_BASE_URL) {
    return requestJson<CaseData>(LOCAL_SAMPLE_CASE_URL);
  }

  return requestJson<CaseData>(`${API_BASE_URL}/cases/${encodeURIComponent(caseId)}`);
}

/**
 * Creates or opens a new investigation case for the chosen mode and difficulty.
 * Currently loads the sample public case; switchable to POST {API_BASE_URL}/cases.
 */
export async function createNewCase(
  mode?: GameMode,
  difficulty?: Difficulty,
): Promise<CaseData> {
  if (!API_BASE_URL) {
    const sampleCase = await fetchCase('case_001');
    return mode ? { ...sampleCase, mode } : sampleCase;
  }

  return requestJson<CaseData>(`${API_BASE_URL}/cases`, {
    method: 'POST',
    body: JSON.stringify({ mode, difficulty }),
  });
}

export async function solveCase(caseId: string): Promise<SolverResult> {
  if (!API_BASE_URL) {
    throw new Error('Backend API is not configured yet (set VITE_API_BASE_URL to enable solving).');
  }

  return requestJson<SolverResult>(`${API_BASE_URL}/cases/${encodeURIComponent(caseId)}/solve`, {
    method: 'POST',
  });
}
