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
 * Assigns each suspect a gender-matched noir pixel-art portrait URL.
 * Deterministic per (caseId, suspect_id, name) so portraits stay consistent
 * within a case, look varied across cases, and avoid duplicates in the same case.
 */
export function getSuspectPortraitMap(
  suspects: Suspect[],
  caseId: string,
): Map<string, string> {
  const result = new Map<string, string>();
  const usedFemale = new Set<number>();
  const usedMale = new Set<number>();

  for (const suspect of suspects) {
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
    result.set(suspect.suspect_id, pool[chosenIdx]);
  }

  return result;
}

interface SuspectPortraitProps {
  src: string;
  alt: string;
  className?: string;
}

export function SuspectPortrait({
  src,
  alt,
  className = 'h-16 w-16',
}: SuspectPortraitProps) {
  return (
    <img
      src={src}
      alt={alt}
      draggable={false}
      className={`pixelated-art shrink-0 border-2 border-wood-500 bg-[#2d0204] object-cover shadow-sm ${className}`}
    />
  );
}
