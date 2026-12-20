import { useCallback, useEffect, useRef, useState } from 'react';
import type { GameMode } from '../types/case';

export const MODE_INTRO_VIDEOS: Record<GameMode, string> = {
  murder: '/videos/murder.mp4',
  theft: '/videos/theft.mp4',
  missing_person: '/videos/missing-person.mp4',
};

export const MODE_LABELS: Record<GameMode, string> = {
  murder: 'Murder',
  theft: 'Theft',
  missing_person: 'Missing Person',
};

export function isGameMode(value: string): value is GameMode {
  return value === 'murder' || value === 'theft' || value === 'missing_person';
}

interface IntroVideoPlayerProps {
  mode: GameMode;
  onComplete: () => void;
}

export function IntroVideoPlayer({ mode, onComplete }: IntroVideoPlayerProps) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const completedRef = useRef(false);
  const [isMuted, setIsMuted] = useState(false);
  const [needsTapToUnmute, setNeedsTapToUnmute] = useState(false);

  const finish = useCallback(() => {
    if (completedRef.current) return;
    completedRef.current = true;
    onComplete();
  }, [onComplete]);

  useEffect(() => {
    completedRef.current = false;
    const video = videoRef.current;
    if (!video) return;

    video.currentTime = 0;
    video.muted = false;
    setIsMuted(false);
    setNeedsTapToUnmute(false);

    const playPromise = video.play();
    if (playPromise !== undefined) {
      playPromise.catch(() => {
        // Fallback if the browser blocks unmuted autoplay
        if (!videoRef.current) return;
        videoRef.current.muted = true;
        setIsMuted(true);
        setNeedsTapToUnmute(true);
        videoRef.current.play().catch(() => {
          finish();
        });
      });
    }
  }, [mode, finish]);

  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        finish();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [finish]);

  const toggleMute = () => {
    const video = videoRef.current;
    if (!video) return;
    const nextMuted = !isMuted;
    video.muted = nextMuted;
    setIsMuted(nextMuted);
    if (!nextMuted) {
      setNeedsTapToUnmute(false);
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={`${MODE_LABELS[mode]} case briefing`}
      className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-[#0d0806] select-none"
    >
      {/* Top dossier header */}
      <div className="pointer-events-none absolute inset-x-0 top-0 z-20 flex items-center justify-between bg-gradient-to-b from-black/80 via-black/40 to-transparent px-6 py-4">
        <div className="flex items-center gap-3">
          <span className="border border-crimson-500 bg-crimson-900/60 px-2.5 py-0.5 font-pixel text-xs font-bold uppercase tracking-widest text-parchment-100">
            Briefing
          </span>
          <span className="font-typewriter text-xs font-bold uppercase tracking-[0.2em] text-brass-300">
            Case Mode // {MODE_LABELS[mode]}
          </span>
        </div>
        <span className="hidden font-mono text-[11px] uppercase tracking-wider text-parchment-300/70 sm:inline">
          Press [ESC] to Skip
        </span>
      </div>

      {/* Full-viewport video preserving aspect ratio */}
      <video
        ref={videoRef}
        src={MODE_INTRO_VIDEOS[mode]}
        playsInline
        autoPlay
        preload="auto"
        onEnded={finish}
        onError={finish}
        className="h-full w-full object-contain"
      />

      {/* Bottom cinema controls */}
      <div className="absolute inset-x-0 bottom-0 z-20 flex items-center justify-end gap-3 bg-gradient-to-t from-black/85 via-black/45 to-transparent px-6 py-5">
        <button
          type="button"
          onClick={toggleMute}
          className="border-2 border-[#24130b] bg-gradient-to-b from-[#9c6543] to-[#633d23] px-3.5 py-1.5 font-mono text-xs font-bold uppercase tracking-wider text-parchment-100 shadow-brassBtn transition hover:brightness-110 active:translate-y-0.5"
        >
          {needsTapToUnmute ? 'Unmute Audio' : isMuted ? 'Unmute' : 'Mute'}
        </button>

        <button
          type="button"
          onClick={finish}
          className="wax-seal-cta rounded-full px-5 py-1.5 font-pixel text-sm font-bold tracking-wider text-parchment-100 transition"
        >
          Skip Intro &gt;&gt;
        </button>
      </div>
    </div>
  );
}
