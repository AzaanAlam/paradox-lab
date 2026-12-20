import { useState } from 'react';
import { accuseSuspect, createNewCase, fetchCase } from './api/caseApi';
import { LandingPage } from './pages/LandingPage';
import { WorkspacePage } from './pages/WorkspacePage';
import type { AccusationResult, CaseData } from './types/case';

export function App() {
  const [activeCase, setActiveCase] = useState<CaseData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [accusationResult, setAccusationResult] = useState<AccusationResult | null>(null);
  const [isAccusing, setIsAccusing] = useState(false);
  const [accuseError, setAccuseError] = useState<string | null>(null);

  const handleNewCase = async (template: string, difficulty: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const loadedCase = await createNewCase(template, difficulty);
      setActiveCase(loadedCase);
      setAccusationResult(null);
      setAccuseError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create case.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleOpenCase = async (caseId: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const loadedCase = await fetchCase(caseId);
      setActiveCase(loadedCase);
      setAccusationResult(null);
      setAccuseError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to open case.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReloadCase = async () => {
    if (!activeCase) return;
    setIsLoading(true);
    setError(null);
    try {
      const refreshedCase = await fetchCase(activeCase.case_id);
      setActiveCase(refreshedCase);
      setAccusationResult(null);
      setAccuseError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to refresh case data.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleAccuse = async (suspectId: string) => {
    if (!activeCase) return;
    setIsAccusing(true);
    setAccuseError(null);
    try {
      const result = await accuseSuspect(activeCase.case_id, suspectId);
      setAccusationResult(result);
    } catch (err) {
      setAccuseError(err instanceof Error ? err.message : 'Failed to accuse.');
    } finally {
      setIsAccusing(false);
    }
  };

  if (!activeCase) {
    return (
      <LandingPage
        onNewCase={handleNewCase}
        onOpenCase={handleOpenCase}
        isLoading={isLoading}
        error={error}
      />
    );
  }

  return (
    <WorkspacePage
      caseData={activeCase}
      onBackHome={() => {
        setActiveCase(null);
        setError(null);
        setAccusationResult(null);
        setAccuseError(null);
      }}
      onReloadCase={handleReloadCase}
      isReloading={isLoading}
      error={error}
      accusationResult={accusationResult}
      isAccusing={isAccusing}
      accuseError={accuseError}
      onAccuse={handleAccuse}
    />
  );
}

export default App;
