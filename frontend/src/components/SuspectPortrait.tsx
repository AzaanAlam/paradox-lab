import type { CSSProperties } from 'react';
import type { Suspect } from '../types/case';

const FEMALE_PORTRAITS = [
  '/suspects/female-1.jpg',
  '/suspects/female-2.jpg',
  '/suspects/female-3.jpg',
  '/suspects/female-4.jpg',
];

const MALE_PORTRAITS = [
  '/suspects/male-1.jpg',
  '/suspects/male-2.jpg',
  '/suspects/male-3.jpg',
  '/suspects/male-4.jpg',
];

// Distinct moody noir palettes applied via CSS filter so every suspect feels unique
// instead of all sharing the same crimson base art.
export interface PortraitStyle {
  src: string;
  filter: string;
  accentHex: string;
  delaySec: number;
  flipX: boolean;
}

const NOIR_PALETTES: Array<{ filter: string; accentHex: string }> = [
  // Steel Blue / Midnight Rain
  { filter: 'hue-rotate(205deg) saturate(0.95) contrast(1.2) brightness(1.12)', accentHex: '#244b6b' },
  // Amber Brass
  { filter: 'hue-rotate(38deg) saturate(1.15) contrast(1.14) brightness(1.12)', accentHex: '#8a5a19' },
  // Banker's Lamp Emerald
  { filter: 'hue-rotate(128deg) saturate(0.9) contrast(1.18) brightness(1.08)', accentHex: '#2c5a37' },
  // Smoky Violet
  { filter: 'hue-rotate(268deg) saturate(1.0) contrast(1.18) brightness(1.12)', accentHex: '#562b63' },
  // Vintage Sepia / Warm Parchment
  { filter: 'sepia(0.85) hue-rotate(-6deg) saturate(0.95) contrast(1.18) brightness(1.12)', accentHex: '#6e5235' },
  // Deep Teal Noir
  { filter: 'hue-rotate(168deg) saturate(0.95) contrast(1.2) brightness(1.1)', accentHex: '#1d5254' },
  // Burnt Copper
  { filter: 'hue-rotate(18deg) saturate(1.25) contrast(1.16) brightness(1.08)', accentHex: '#7c3618' },
  // Classic Crimson Noir
  { filter: 'hue-rotate(-4deg) saturate(1.05) contrast(1.16) brightness(1.08)', accentHex: '#6e1818' },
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
 * Assigns each suspect a gender-matched noir pixel-art portrait and a distinct
 * color palette, deterministic per (caseId, suspect_id, name).
 */
export function getSuspectPortraitMap(
  suspects: Suspect[],
  caseId: string,
): Map<string, PortraitStyle> {
  const result = new Map<string, PortraitStyle>();
  const femaleUseCount = new Array<number>(FEMALE_PORTRAITS.length).fill(0);
  const maleUseCount = new Array<number>(MALE_PORTRAITS.length).fill(0);
  const usedPalettes = new Set<number>();

  suspects.forEach((suspect, index) => {
    const gender = inferGender(suspect.name);
    const pool = gender === 'female' ? FEMALE_PORTRAITS : MALE_PORTRAITS;
    const useCounts = gender === 'female' ? femaleUseCount : maleUseCount;

    // Pick the least-used portrait (starting from a hashed offset) so faces
    // stay diverse even when a hard case has 5+ suspects of the same gender.
    const minCount = Math.min(...useCounts);
    const startIdx = hashString(`${caseId}:${suspect.suspect_id}:${suspect.name}`) % pool.length;
    let chosenIdx = startIdx;
    for (let offset = 0; offset < pool.length; offset++) {
      const candidate = (startIdx + offset) % pool.length;
      if (useCounts[candidate] === minCount) {
        chosenIdx = candidate;
        break;
      }
    }
    const repeatNumber = useCounts[chosenIdx];
    useCounts[chosenIdx] += 1;

    // Guarantee a distinct color palette for every suspect (up to 8 suspects).
    const paletteStart = hashString(`${caseId}:palette:${suspect.suspect_id}:${suspect.name}`) % NOIR_PALETTES.length;
    let paletteIdx = paletteStart;
    for (let offset = 0; offset < NOIR_PALETTES.length; offset++) {
      const candidate = (paletteStart + offset) % NOIR_PALETTES.length;
      if (!usedPalettes.has(candidate)) {
        paletteIdx = candidate;
        break;
      }
    }
    usedPalettes.add(paletteIdx);

    const palette = NOIR_PALETTES[paletteIdx];
    result.set(suspect.suspect_id, {
      src: pool[chosenIdx],
      filter: palette.filter,
      accentHex: palette.accentHex,
      delaySec: (index * 0.55) % 3.8,
      // Mirror repeated base portraits so 5th/6th same-gender suspects look distinct.
      flipX: repeatNumber % 2 === 1,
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
  const imgStyle = {
    filter: portrait.filter,
    animationDelay: `${portrait.delaySec}s`,
    '--portrait-flip': portrait.flipX ? -1 : 1,
  } as CSSProperties;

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
