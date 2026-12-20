import { useState } from 'react';
import { accuseSuspect, createNewCase, fetchCase } from './api/caseApi';
import { LandingPage } from './pages/LandingPage';
import { ReportPage } from './pages/ReportPage';
import { WorkspacePage } from './pages/WorkspacePage';
import type { AccusationResult, CaseData } from './types/case';

export function App() {
  const [activeCase, setActiveCase] = useState<CaseData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [accusedSuspectId, setAccusedSuspectId] = useState<string | null>(null);
  const [accusationResult, setAccusationResult] = useState<AccusationResult | null>(null);
  const [isAccusing, setIsAccusing] = useState(false);
  const [accuseError, setAccuseError] = useState<string | null>(null);

  const clearAccusation = () => {
    setAccusedSuspectId(null);
    setAccusationResult(null);
    setAccuseError(null);
  };

  const handleNewCase = async (template: string, difficulty: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const loadedCase = await createNewCase(template, difficulty);
      setActiveCase(loadedCase);
      clearAccusation();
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
      clearAccusation();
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
      clearAccusation();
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
      setAccusedSuspectId(suspectId);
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

  // End the accuse flow on the dedicated case report screen.
  if (accusationResult) {
    return (
      <ReportPage
        caseData={activeCase}
        accusedSuspectId={accusedSuspectId}
        accusationResult={accusationResult}
        onReopenCase={clearAccusation}
        onBackHome={() => {
          setActiveCase(null);
          setError(null);
          clearAccusation();
        }}
      />
    );
  }

  return (
    <WorkspacePage
      caseData={activeCase}
      onBackHome={() => {
        setActiveCase(null);
        setError(null);
        clearAccusation();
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
