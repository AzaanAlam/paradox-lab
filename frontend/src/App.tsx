import { useState } from 'react';
import { createNewCase, fetchCase } from './api/caseApi';
import { LandingPage } from './pages/LandingPage';
import { WorkspacePage } from './pages/WorkspacePage';
import type { CaseData } from './types/case';

export function App() {
  const [activeCase, setActiveCase] = useState<CaseData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleNewCase = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const loadedCase = await createNewCase();
      setActiveCase(loadedCase);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load case data.');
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
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to refresh case data.');
    } finally {
      setIsLoading(false);
    }
  };

  if (!activeCase) {
    return <LandingPage onNewCase={handleNewCase} isLoading={isLoading} error={error} />;
  }

  return (
    <WorkspacePage
      caseData={activeCase}
      onBackHome={() => {
        setActiveCase(null);
        setError(null);
      }}
      onReloadCase={handleReloadCase}
      isReloading={isLoading}
      error={error}
    />
  );
}

export default App;
