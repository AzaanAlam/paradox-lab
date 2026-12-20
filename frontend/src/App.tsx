import { useState } from 'react';
import { accuseSuspect, createNewCase, fetchCase } from './api/caseApi';
import { IntroVideoPlayer, isGameMode } from './components/IntroVideoPlayer';
import { LandingPage } from './pages/LandingPage';
import { ReportPage } from './pages/ReportPage';
import { WorkspacePage } from './pages/WorkspacePage';
import type { AccusationResult, CaseData, GameMode } from './types/case';

export function App() {
  const [activeCase, setActiveCase] = useState<CaseData | null>(null);
  const [activeMode, setActiveMode] = useState<GameMode | null>(null);
  const [isPlayingIntro, setIsPlayingIntro] = useState(false);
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
    const mode = isGameMode(template) ? template : null;
    setActiveMode(mode);
    setActiveCase(null);
    clearAccusation();
    setIsLoading(true);
    setError(null);
    // Play the chosen game mode intro briefing while the new case loads in the background.
    setIsPlayingIntro(mode !== null);

    try {
      const loadedCase = await createNewCase(template, difficulty);
      setActiveCase(loadedCase);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create case.');
      setIsPlayingIntro(false);
    } finally {
      setIsLoading(false);
    }
  };

  const handleOpenCase = async (caseId: string) => {
    setActiveMode(null);
    setIsPlayingIntro(false);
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

  if (isPlayingIntro && activeMode) {
    return (
      <IntroVideoPlayer
        mode={activeMode}
        onComplete={() => setIsPlayingIntro(false)}
      />
    );
  }

  if (!activeCase) {
    if (isLoading) {
      return (
        <div className="flex h-screen w-screen items-center justify-center bg-[#1b120e] text-parchment-100">
          <div className="wood-hud px-6 py-4 text-center">
            <p className="font-pixel text-lg tracking-wider text-brass-300">
              OPENING CASE FILE...
            </p>
          </div>
        </div>
      );
    }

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
          setActiveMode(null);
          setIsPlayingIntro(false);
          setError(null);
          clearAccusation();
        }}
      />
    );
  }

  return (
    <WorkspacePage
      caseData={activeCase}
      mode={activeMode}
      onBackHome={() => {
        setActiveCase(null);
        setActiveMode(null);
        setIsPlayingIntro(false);
        setError(null);
        clearAccusation();
      }}
      onReplayIntro={activeMode ? () => setIsPlayingIntro(true) : undefined}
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
