import { useState } from 'react';
import { createNewCase, fetchCase } from './api/caseApi';
import { IntroVideoPlayer } from './components/IntroVideoPlayer';
import { LandingPage } from './pages/LandingPage';
import { WorkspacePage } from './pages/WorkspacePage';
import type { CaseData, Difficulty, GameMode } from './types/case';

export function App() {
  const [activeCase, setActiveCase] = useState<CaseData | null>(null);
  const [selectedMode, setSelectedMode] = useState<GameMode>('murder');
  const [isPlayingIntro, setIsPlayingIntro] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleNewCase = async (mode: GameMode, difficulty: Difficulty) => {
    setSelectedMode(mode);
    setActiveCase(null);
    setError(null);
    setIsLoading(true);
    setIsPlayingIntro(true);

    try {
      const loadedCase = await createNewCase(mode, difficulty);
      setActiveCase(loadedCase);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load case data.');
      setIsPlayingIntro(false);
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
      setActiveCase({ ...refreshedCase, mode: activeCase.mode ?? selectedMode });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to refresh case data.');
    } finally {
      setIsLoading(false);
    }
  };

  if (isPlayingIntro) {
    return (
      <IntroVideoPlayer
        mode={selectedMode}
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

    return <LandingPage onNewCase={handleNewCase} isLoading={isLoading} error={error} />;
  }

  return (
    <WorkspacePage
      caseData={activeCase}
      mode={activeCase.mode ?? selectedMode}
      onBackHome={() => {
        setActiveCase(null);
        setIsPlayingIntro(false);
        setError(null);
      }}
      onReplayIntro={() => setIsPlayingIntro(true)}
      onReloadCase={handleReloadCase}
      isReloading={isLoading}
      error={error}
    />
  );
}

export default App;
