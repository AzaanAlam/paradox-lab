import type { CSSProperties } from 'react';
import type { Suspect } from '../types/case';

export interface PortraitStyle {
  src: string;
  filter: string;
  accentHex: string;
  delaySec: number;
}

// Vibrant indie cartoon pixel-art female portraits — keep true colors (no hue shift).
const FEMALE_PORTRAITS: Array<{ src: string; accentHex: string; filter: string }> = [
  { src: '/suspects/female-1.jpg', accentHex: '#c89d54', filter: 'contrast(1.04) saturate(1.05)' },
  { src: '/suspects/female-2.jpg', accentHex: '#5e8261', filter: 'contrast(1.04) saturate(1.05)' },
  { src: '/suspects/female-3.jpg', accentHex: '#536d8a', filter: 'contrast(1.04) saturate(1.05)' },
  { src: '/suspects/female-4.jpg', accentHex: '#78506e', filter: 'contrast(1.04) saturate(1.05)' },
];

// Pixel-art male portraits styled with distinct moody noir color filters (replacing plain red).
// Ready to swap for matching cartoon male art once image-gen quota resets.
const MALE_PORTRAITS: Array<{ src: string; accentHex: string; filter: string }> = [
  {
    src: '/suspects/male-1.jpg',
    accentHex: '#2f5f8a',
    filter: 'hue-rotate(205deg) saturate(0.95) contrast(1.2) brightness(1.12)',
  },
  {
    src: '/suspects/male-2.jpg',
    accentHex: '#a16b1f',
    filter: 'hue-rotate(38deg) saturate(1.15) contrast(1.14) brightness(1.12)',
  },
  {
    src: '/suspects/male-3.jpg',
    accentHex: '#356f45',
    filter: 'hue-rotate(128deg) saturate(0.9) contrast(1.18) brightness(1.08)',
  },
  {
    src: '/suspects/male-4.jpg',
    accentHex: '#7c5d3d',
    filter: 'sepia(0.85) hue-rotate(-6deg) saturate(0.95) contrast(1.18) brightness(1.12)',
  },
];

// Matches backend/app/services/generator.py NAME_POOL (plus common fallbacks).
const FEMALE_NAMES = new Set([
  'alice', 'carol', 'eve', 'grace', 'iris', 'kelly',
  'clara', 'diana', 'elena', 'fiona', 'hannah', 'julia',
  'laura', 'maya', 'nina', 'olivia', 'rachel', 'sarah', 'zoe',
]);

const MALE_NAMES = new Set([
  'bob', 'dave', 'frank', 'hank', 'jack', 'leo',
  'adam', 'ben', 'charles', 'daniel', 'ethan', 'george',
  'henry', 'ivan', 'james', 'liam', 'mark', 'noah', 'oscar', 'paul', 'sam',
]);

function inferGender(name: string): 'female' | 'male' {
  const firstName = name.trim().toLowerCase().split(/\s+/)[0] ?? '';
  if (FEMALE_NAMES.has(firstName)) return 'female';
  if (MALE_NAMES.has(firstName)) return 'male';
  return firstName.length % 2 === 0 ? 'female' : 'male';
}

function hashString(input: string): number {
  let hash = 2166136261;
  for (let i = 0; i < input.length; i++) {
    hash ^= input.charCodeAt(i);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}

/**
 * Assigns each suspect a gender-matched pixel-art portrait with unique colors,
 * deterministic per (caseId, suspect_id, name).
 */
export function getSuspectPortraitMap(
  suspects: Suspect[],
  caseId: string,
): Map<string, PortraitStyle> {
  const result = new Map<string, PortraitStyle>();
  const usedFemale = new Set<number>();
  const usedMale = new Set<number>();

  suspects.forEach((suspect, index) => {
    const gender = inferGender(suspect.name);
    const pool = gender === 'female' ? FEMALE_PORTRAITS : MALE_PORTRAITS;
    const used = gender === 'female' ? usedFemale : usedMale;

    const startIdx = hashString(`${caseId}:${suspect.suspect_id}:${suspect.name}`) % pool.length;
    let chosenIdx = startIdx;
    for (let offset = 0; offset < pool.length; offset++) {
      const candidate = (startIdx + offset) % pool.length;
      if (!used.has(candidate)) {
        chosenIdx = candidate;
        break;
      }
    }
    used.add(chosenIdx);

    const picked = pool[chosenIdx];
    result.set(suspect.suspect_id, {
      src: picked.src,
      filter: picked.filter,
      accentHex: picked.accentHex,
      delaySec: (index * 0.55) % 3.8,
    });
  });

  return result;
}

interface SuspectPortraitProps {
  portrait: PortraitStyle;
  alt: string;
  className?: string;
}

export function SuspectPortrait({
  portrait,
  alt,
  className = 'h-20 w-20',
}: SuspectPortraitProps) {
  const imgStyle: CSSProperties = {
    filter: portrait.filter,
    animationDelay: `${portrait.delaySec}s`,
  };

  return (
    <div
      className={`suspect-portrait-frame shrink-0 shadow-sm transition-colors group-hover:border-brass-400 ${className}`}
      style={{ borderColor: portrait.accentHex }}
    >
      <img
        src={portrait.src}
        alt={alt}
        draggable={false}
        style={imgStyle}
        className="suspect-portrait-img h-full w-full object-cover"
      />
    </div>
  );
}
