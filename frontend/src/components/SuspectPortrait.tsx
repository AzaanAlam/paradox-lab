import type { ReactNode } from 'react';
import type { Suspect } from '../types/case';

// Clean 28x28 chunky deadpan indie pixel-art portraits (shared single art style
// across ALL males and females, inspired by retro RPG / indie mystery sprites).
const OUT = '#0d0a0c';

const SKIN_TONES = [
  { base: '#f3d4be', shade: '#d4a68e', blush: '#dca296', lip: '#996f62' },
  { base: '#efd0b6', shade: '#cca086', blush: '#d6998c', lip: '#8f6559' },
  { base: '#e2b594', shade: '#ba8869', blush: '#c98874', lip: '#7e5245' },
  { base: '#c9936d', shade: '#9e6b4a', blush: '#b07257', lip: '#693f33' },
  { base: '#f6dcc9', shade: '#d9b19c', blush: '#e0aba2', lip: '#a3776c' },
];

const BG_PALETTES = [
  { bg: '#6c506b', border: '#9c789a' }, // dusty plum (like ref 2)
  { bg: '#485b73', border: '#6d86a8' }, // slate blue
  { bg: '#4f6956', border: '#74967d' }, // muted sage
  { bg: '#7d6647', border: '#a88c65' }, // muted ochre
  { bg: '#3e5e63', border: '#5f8a91' }, // moody teal
  { bg: '#734b52', border: '#9e6c75' }, // dusty rose
  { bg: '#5a5c49', border: '#82856c' }, // dark olive
  { bg: '#584a45', border: '#826e67' }, // warm cocoa
];

const HAIR_COLORS = {
  black: { main: '#161318', hi: '#2b2430' },
  espresso: { main: '#2e1f1c', hi: '#4a332e' },
  auburn: { main: '#5c2b21', hi: '#824032' },
  chestnut: { main: '#4f3626', hi: '#73513a' },
  blonde: { main: '#9e7d4c', hi: '#c29e68' },
  silver: { main: '#6f7378', hi: '#9aa0a6' },
};

const OUTFIT_COLORS = {
  hoodieBlack: { main: '#252329', shade: '#18161b', inner: '#36323b' },
  oliveJacket: { main: '#636154', shade: '#49473d', inner: '#40423d' },
  burgundy: { main: '#6e2c35', shade: '#4e1d24', inner: '#873d47' },
  navy: { main: '#2e3e54', shade: '#1f2b3b', inner: '#d9d2c5' },
  mustard: { main: '#9e7c3e', shade: '#785c2a', inner: '#38322c' },
  plum: { main: '#4d354f', shade: '#362338', inner: '#69496b' },
  brownCoat: { main: '#694d38', shade: '#4a3425', inner: '#d9ccb8' },
  sageSweater: { main: '#4b6b58', shade: '#354f40', inner: '#d8d0c0' },
};

type FemaleVariant =
  | 'long-parted'
  | 'bob-bangs'
  | 'high-bun'
  | 'curly-glasses'
  | 'wavy-side'
  | 'pixie-scarf';

type MaleVariant =
  | 'hoodie-glasses'
  | 'beanie-parka'
  | 'sidepart-vest'
  | 'curly-glasses'
  | 'slick-turtleneck'
  | 'mustache-tweed';

type CharacterVariant = FemaleVariant | MaleVariant;

export interface PortraitSpec {
  gender: 'female' | 'male';
  variant: CharacterVariant;
  bg: string;
  border: string;
  skin: (typeof SKIN_TONES)[number];
  hair: { main: string; hi: string };
  outfit: (typeof OUTFIT_COLORS)[keyof typeof OUTFIT_COLORS];
  hasGlasses: boolean;
  glassesStyle: 'square' | 'round';
  hasEarrings: boolean;
  delaySec: number;
  blinkDelaySec: number;
}

const FEMALE_PRESETS: Array<{
  variant: FemaleVariant;
  hair: { main: string; hi: string };
  outfit: (typeof OUTFIT_COLORS)[keyof typeof OUTFIT_COLORS];
  hasGlasses: boolean;
  glassesStyle: 'square' | 'round';
  hasEarrings: boolean;
}> = [
  { variant: 'long-parted', hair: HAIR_COLORS.black, outfit: OUTFIT_COLORS.oliveJacket, hasGlasses: false, glassesStyle: 'round', hasEarrings: false },
  { variant: 'bob-bangs', hair: HAIR_COLORS.auburn, outfit: OUTFIT_COLORS.navy, hasGlasses: false, glassesStyle: 'round', hasEarrings: true },
  { variant: 'high-bun', hair: HAIR_COLORS.espresso, outfit: OUTFIT_COLORS.burgundy, hasGlasses: false, glassesStyle: 'round', hasEarrings: true },
  { variant: 'curly-glasses', hair: HAIR_COLORS.chestnut, outfit: OUTFIT_COLORS.sageSweater, hasGlasses: true, glassesStyle: 'round', hasEarrings: false },
  { variant: 'wavy-side', hair: HAIR_COLORS.blonde, outfit: OUTFIT_COLORS.plum, hasGlasses: false, glassesStyle: 'round', hasEarrings: true },
  { variant: 'pixie-scarf', hair: HAIR_COLORS.black, outfit: OUTFIT_COLORS.mustard, hasGlasses: true, glassesStyle: 'square', hasEarrings: false },
];

const MALE_PRESETS: Array<{
  variant: MaleVariant;
  hair: { main: string; hi: string };
  outfit: (typeof OUTFIT_COLORS)[keyof typeof OUTFIT_COLORS];
  hasGlasses: boolean;
  glassesStyle: 'square' | 'round';
  hasEarrings: boolean;
}> = [
  { variant: 'hoodie-glasses', hair: HAIR_COLORS.black, outfit: OUTFIT_COLORS.hoodieBlack, hasGlasses: true, glassesStyle: 'square', hasEarrings: false },
  { variant: 'beanie-parka', hair: HAIR_COLORS.espresso, outfit: OUTFIT_COLORS.oliveJacket, hasGlasses: false, glassesStyle: 'square', hasEarrings: false },
  { variant: 'sidepart-vest', hair: HAIR_COLORS.chestnut, outfit: OUTFIT_COLORS.brownCoat, hasGlasses: false, glassesStyle: 'square', hasEarrings: false },
  { variant: 'curly-glasses', hair: HAIR_COLORS.auburn, outfit: OUTFIT_COLORS.sageSweater, hasGlasses: true, glassesStyle: 'round', hasEarrings: false },
  { variant: 'slick-turtleneck', hair: HAIR_COLORS.black, outfit: OUTFIT_COLORS.plum, hasGlasses: false, glassesStyle: 'square', hasEarrings: false },
  { variant: 'mustache-tweed', hair: HAIR_COLORS.silver, outfit: OUTFIT_COLORS.brownCoat, hasGlasses: false, glassesStyle: 'round', hasEarrings: false },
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
 * Assigns every suspect a unique, gender-matched deadpan pixel-art character
 * and unique background color within the case (6 female + 6 male presets).
 */
export function getSuspectPortraitMap(
  suspects: Suspect[],
  caseId: string,
): Map<string, PortraitSpec> {
  const result = new Map<string, PortraitSpec>();
  const usedFemale = new Set<number>();
  const usedMale = new Set<number>();
  const usedBgs = new Set<number>();

  suspects.forEach((suspect, index) => {
    const gender = inferGender(suspect.name);
    const presets = gender === 'female' ? FEMALE_PRESETS : MALE_PRESETS;
    const used = gender === 'female' ? usedFemale : usedMale;

    const startPreset = hashString(`${caseId}:${suspect.suspect_id}:${suspect.name}`) % presets.length;
    let presetIdx = startPreset;
    for (let offset = 0; offset < presets.length; offset++) {
      const candidate = (startPreset + offset) % presets.length;
      if (!used.has(candidate)) {
        presetIdx = candidate;
        break;
      }
    }
    used.add(presetIdx);
    const preset = presets[presetIdx];

    const startBg = hashString(`${caseId}:bg:${suspect.suspect_id}:${suspect.name}`) % BG_PALETTES.length;
    let bgIdx = startBg;
    for (let offset = 0; offset < BG_PALETTES.length; offset++) {
      const candidate = (startBg + offset) % BG_PALETTES.length;
      if (!usedBgs.has(candidate)) {
        bgIdx = candidate;
        break;
      }
    }
    usedBgs.add(bgIdx);

    const skinIdx = hashString(`${caseId}:skin:${suspect.name}`) % SKIN_TONES.length;
    const bgPalette = BG_PALETTES[bgIdx];

    result.set(suspect.suspect_id, {
      gender,
      variant: preset.variant,
      bg: bgPalette.bg,
      border: bgPalette.border,
      skin: SKIN_TONES[skinIdx],
      hair: preset.hair,
      outfit: preset.outfit,
      hasGlasses: preset.hasGlasses,
      glassesStyle: preset.glassesStyle,
      hasEarrings: preset.hasEarrings,
      delaySec: (index * 0.45) % 3.2,
      blinkDelaySec: (index * 1.15) % 4.8,
    });
  });

  return result;
}

// Helper to draw crisp pixel blocks on our 28x28 SVG grid.
function px(x: number, y: number, w: number, h: number, fill: string, key?: string) {
  return <rect key={key ?? `${x}-${y}-${w}-${h}-${fill}`} x={x} y={y} width={w} height={h} fill={fill} />;
}

function renderHairBack(spec: PortraitSpec): ReactNode {
  const { main, hi } = spec.hair;
  switch (spec.variant) {
    case 'long-parted':
      return (
        <>
          {px(6, 5, 16, 19, OUT)}
          {px(7, 6, 14, 18, main)}
          {px(5, 9, 2, 16, OUT)}
          {px(6, 10, 2, 15, main)}
          {px(21, 9, 2, 16, OUT)}
          {px(20, 10, 2, 15, main)}
          {px(4, 14, 2, 12, OUT)}
          {px(5, 15, 2, 12, main)}
          {px(22, 14, 2, 12, OUT)}
          {px(21, 15, 2, 12, main)}
          {px(8, 7, 2, 5, hi)}
          {px(18, 7, 2, 4, hi)}
        </>
      );
    case 'bob-bangs':
      return (
        <>
          {px(6, 5, 16, 16, OUT)}
          {px(7, 6, 14, 14, main)}
          {px(5, 9, 2, 11, OUT)}
          {px(6, 10, 2, 9, main)}
          {px(21, 9, 2, 11, OUT)}
          {px(20, 10, 2, 9, main)}
          {px(8, 7, 3, 2, hi)}
          {px(17, 7, 3, 2, hi)}
        </>
      );
    case 'high-bun':
      return (
        <>
          {px(10, 1, 8, 5, OUT)}
          {px(11, 2, 6, 4, main)}
          {px(12, 2, 2, 1, hi)}
          {px(7, 5, 14, 10, OUT)}
          {px(8, 6, 12, 9, main)}
          {px(9, 6, 3, 1, hi)}
        </>
      );
    case 'curly-glasses':
      return (
        <>
          {px(5, 4, 18, 16, OUT)}
          {px(6, 5, 16, 14, main)}
          {px(4, 8, 2, 8, OUT)}
          {px(5, 9, 2, 7, main)}
          {px(22, 8, 2, 8, OUT)}
          {px(21, 9, 2, 7, main)}
          {px(7, 6, 2, 2, hi)}
          {px(18, 6, 2, 2, hi)}
          {px(5, 11, 1, 2, hi)}
        </>
      );
    case 'wavy-side':
      return (
        <>
          {px(6, 5, 16, 19, OUT)}
          {px(7, 6, 14, 18, main)}
          {px(5, 10, 2, 13, OUT)}
          {px(6, 11, 2, 12, main)}
          {px(21, 10, 2, 14, OUT)}
          {px(20, 11, 2, 13, main)}
          {px(8, 7, 4, 2, hi)}
        </>
      );
    case 'pixie-scarf':
      return (
        <>
          {px(7, 4, 14, 10, OUT)}
          {px(8, 5, 12, 9, main)}
          {px(9, 5, 3, 2, hi)}
        </>
      );
    case 'beanie-parka':
      return (
        <>
          {px(7, 2, 14, 8, OUT)}
          {px(8, 3, 12, 7, '#3b4248')}
          {px(10, 3, 8, 2, '#515b63')}
          {px(6, 7, 16, 3, OUT)}
          {px(7, 8, 14, 2, '#4b5359')}
          {px(7, 10, 2, 4, main)}
          {px(19, 10, 2, 4, main)}
        </>
      );
    case 'sidepart-vest':
      return (
        <>
          {px(7, 4, 14, 10, OUT)}
          {px(8, 5, 12, 9, main)}
          {px(9, 5, 5, 2, hi)}
        </>
      );
    case 'slick-turtleneck':
      return (
        <>
          {px(7, 4, 14, 9, OUT)}
          {px(8, 5, 12, 8, main)}
          {px(9, 5, 10, 1, hi)}
        </>
      );
    case 'mustache-tweed':
      return (
        <>
          {px(7, 5, 14, 9, OUT)}
          {px(8, 6, 12, 8, main)}
          {px(9, 6, 10, 2, hi)}
        </>
      );
    case 'hoodie-glasses':
    default:
      return (
        <>
          {px(7, 3, 14, 11, OUT)}
          {px(8, 4, 12, 10, main)}
          {px(6, 6, 16, 7, OUT)}
          {px(7, 7, 14, 6, main)}
          {px(5, 8, 2, 5, OUT)}
          {px(6, 9, 2, 4, main)}
          {px(21, 8, 2, 5, OUT)}
          {px(20, 9, 2, 4, main)}
          {px(10, 5, 2, 1, hi)}
          {px(16, 6, 2, 1, hi)}
        </>
      );
  }
}

function renderHairFront(spec: PortraitSpec): ReactNode {
  const { main, hi } = spec.hair;
  switch (spec.variant) {
    case 'long-parted':
      // Classic deadpan middle-parted strands framing the cheeks (matches ref 1)
      return (
        <>
          {px(8, 6, 5, 4, main)}
          {px(15, 6, 5, 4, main)}
          {px(8, 10, 2, 4, main)}
          {px(18, 10, 2, 4, main)}
          {px(7, 12, 2, 7, main)}
          {px(19, 12, 2, 7, main)}
          {px(11, 7, 1, 2, main)}
          {px(16, 7, 1, 2, main)}
          {px(9, 6, 1, 2, hi)}
        </>
      );
    case 'bob-bangs':
      return (
        <>
          {px(8, 6, 12, 5, main)}
          {px(11, 10, 1, 1, spec.skin.base)}
          {px(16, 10, 1, 1, spec.skin.base)}
          {px(8, 11, 1, 6, main)}
          {px(19, 11, 1, 6, main)}
          {px(9, 7, 3, 1, hi)}
        </>
      );
    case 'high-bun':
      return (
        <>
          {px(8, 6, 12, 3, main)}
          {px(8, 9, 1, 3, main)}
          {px(19, 9, 1, 3, main)}
          {px(13, 8, 1, 1, main)}
          {px(10, 6, 2, 1, hi)}
        </>
      );
    case 'curly-glasses':
      return (
        <>
          {px(7, 6, 14, 4, main)}
          {px(8, 10, 2, 1, main)}
          {px(13, 10, 2, 1, main)}
          {px(18, 10, 2, 1, main)}
          {px(9, 7, 2, 1, hi)}
        </>
      );
    case 'wavy-side':
      return (
        <>
          {px(8, 6, 12, 3, main)}
          {px(8, 9, 4, 2, main)}
          {px(18, 9, 2, 5, main)}
          {px(8, 11, 1, 5, main)}
          {px(9, 7, 3, 1, hi)}
        </>
      );
    case 'pixie-scarf':
      return (
        <>
          {px(8, 6, 12, 3, main)}
          {px(8, 9, 3, 2, main)}
          {px(16, 9, 3, 1, main)}
          {px(12, 9, 1, 2, main)}
        </>
      );
    case 'beanie-parka':
      return (
        <>
          {px(8, 9, 12, 1, main)}
          {px(9, 10, 2, 1, main)}
          {px(17, 10, 2, 1, main)}
        </>
      );
    case 'sidepart-vest':
      return (
        <>
          {px(8, 6, 12, 3, main)}
          {px(8, 9, 5, 2, main)}
          {px(16, 9, 4, 1, main)}
          {px(10, 6, 3, 1, hi)}
        </>
      );
    case 'slick-turtleneck':
      return (
        <>
          {px(8, 6, 12, 2, main)}
          {px(8, 8, 1, 2, main)}
          {px(19, 8, 1, 2, main)}
          {px(10, 6, 4, 1, hi)}
        </>
      );
    case 'mustache-tweed':
      return (
        <>
          {px(8, 6, 12, 3, main)}
          {px(8, 9, 1, 2, main)}
          {px(19, 9, 1, 2, main)}
          {px(10, 6, 3, 1, hi)}
        </>
      );
    case 'hoodie-glasses':
    default:
      // Fluffy messy bangs poking down above big glasses (matches ref 2)
      return (
        <>
          {px(8, 5, 12, 5, main)}
          {px(9, 10, 2, 2, main)}
          {px(13, 10, 1, 2, main)}
          {px(16, 10, 2, 2, main)}
          {px(19, 9, 1, 3, main)}
          {px(8, 9, 1, 3, main)}
          {px(11, 6, 2, 1, hi)}
        </>
      );
  }
}

function renderOutfit(spec: PortraitSpec): ReactNode {
  const { main, shade, inner } = spec.outfit;
  return (
    <>
      {/* Shoulder silhouette outline */}
      {px(5, 21, 18, 7, OUT)}
      {px(3, 23, 22, 5, OUT)}
      {/* Torso fill */}
      {px(6, 22, 16, 6, main)}
      {px(4, 24, 20, 4, main)}
      {/* Side shading */}
      {px(4, 24, 3, 4, shade)}
      {px(21, 24, 3, 4, shade)}
      {/* Collar / neckline detail */}
      {spec.variant === 'hoodie-glasses' ? (
        <>
          {px(9, 21, 10, 2, OUT)}
          {px(10, 22, 8, 6, shade)}
          {px(11, 22, 6, 6, main)}
          {px(13, 23, 1, 5, OUT)}
        </>
      ) : spec.variant === 'pixie-scarf' ? (
        <>
          {px(8, 20, 12, 4, OUT)}
          {px(9, 21, 10, 3, '#52575e')}
          {px(10, 21, 8, 1, '#6c737c')}
          {px(15, 24, 3, 4, '#52575e')}
        </>
      ) : spec.variant === 'high-bun' || spec.variant === 'slick-turtleneck' ? (
        <>
          {px(10, 19, 8, 3, OUT)}
          {px(11, 20, 6, 2, main)}
          {px(11, 21, 6, 1, inner)}
        </>
      ) : (
        <>
          {px(11, 22, 6, 6, inner)}
          {px(10, 22, 1, 4, OUT)}
          {px(17, 22, 1, 4, OUT)}
        </>
      )}
    </>
  );
}

function renderGlasses(spec: PortraitSpec): ReactNode {
  if (!spec.hasGlasses) return null;
  if (spec.glassesStyle === 'square') {
    return (
      <>
        {px(8, 12, 5, 4, OUT)}
        {px(9, 13, 3, 2, 'rgba(255,255,255,0.08)')}
        {px(15, 12, 5, 4, OUT)}
        {px(16, 13, 3, 2, 'rgba(255,255,255,0.08)')}
        {px(13, 13, 2, 1, OUT)}
        {px(7, 13, 1, 1, OUT)}
        {px(20, 13, 1, 1, OUT)}
        {/* Open inner lenses */}
        {px(9, 13, 3, 2, spec.skin.base)}
        {px(16, 13, 3, 2, spec.skin.base)}
        {/* Re-draw deadpan pupils inside lenses */}
        {px(9, 13, 3, 1, OUT)}
        {px(10, 14, 1, 1, OUT)}
        {px(16, 13, 3, 1, OUT)}
        {px(17, 14, 1, 1, OUT)}
      </>
    );
  }
  return (
    <>
      {px(9, 12, 3, 1, OUT)}
      {px(9, 16, 3, 1, OUT)}
      {px(8, 13, 1, 3, OUT)}
      {px(12, 13, 1, 3, OUT)}
      {px(16, 12, 3, 1, OUT)}
      {px(16, 16, 3, 1, OUT)}
      {px(15, 13, 1, 3, OUT)}
      {px(19, 13, 1, 3, OUT)}
      {px(13, 13, 2, 1, OUT)}
    </>
  );
}

interface SuspectPortraitProps {
  portrait: PortraitSpec;
  alt: string;
  className?: string;
}

export function SuspectPortrait({
  portrait,
  alt,
  className = 'h-20 w-20',
}: SuspectPortraitProps) {
  const { skin, gender } = portrait;
  const isNarrowChin = gender === 'female';

  return (
    <div
      className={`suspect-portrait-frame shrink-0 shadow-sm transition-colors group-hover:border-brass-400 ${className}`}
      style={{ backgroundColor: portrait.bg, borderColor: portrait.border }}
    >
      <svg
        role="img"
        aria-label={alt}
        viewBox="0 0 28 28"
        preserveAspectRatio="xMidYMid slice"
        shapeRendering="crispEdges"
        style={{ animationDelay: `${portrait.delaySec}s` }}
        className="suspect-portrait-svg h-full w-full"
      >
        {/* Solid moody indie background */}
        <rect width="28" height="28" fill={portrait.bg} />

        {/* Back hair / beanie */}
        {renderHairBack(portrait)}

        {/* Outfit & shoulders */}
        {renderOutfit(portrait)}

        {/* Neck + chin drop shadow */}
        {px(11, 18, 6, 5, OUT)}
        {px(12, 18, 4, 5, skin.base)}
        {px(12, 19, 4, 1, skin.shade)}

        {/* Ears */}
        {px(6, 13, 2, 3, OUT)}
        {px(7, 13, 1, 2, skin.base)}
        {px(20, 13, 2, 3, OUT)}
        {px(20, 13, 1, 2, skin.base)}
        {portrait.hasEarrings && (
          <>
            {px(7, 16, 1, 1, '#e8b954')}
            {px(20, 16, 1, 1, '#e8b954')}
          </>
        )}

        {/* Head outline */}
        {px(7, 6, 14, 12, OUT)}
        {px(8, 17, 12, 2, OUT)}
        {isNarrowChin ? px(10, 18, 8, 2, OUT) : px(9, 18, 10, 2, OUT)}

        {/* Head skin fill */}
        {px(8, 7, 12, 10, skin.base)}
        {isNarrowChin ? (
          <>
            {px(9, 17, 10, 1, skin.base)}
            {px(11, 18, 6, 1, skin.base)}
          </>
        ) : (
          <>
            {px(9, 17, 10, 1, skin.base)}
            {px(10, 18, 8, 1, skin.base)}
          </>
        )}

        {/* Soft under-eye / cheek shading for deadpan indie vibe */}
        {px(9, 15, 2, 1, skin.blush)}
        {px(17, 15, 2, 1, skin.blush)}

        {/* Eyebrows */}
        {px(9, 11, 3, 1, OUT)}
        {px(16, 11, 3, 1, OUT)}

        {/* Sleepy deadpan eyes */}
        {px(9, 13, 3, 1, OUT)}
        {px(10, 14, 1, 1, OUT)}
        {px(16, 13, 3, 1, OUT)}
        {px(17, 14, 1, 1, OUT)}

        {/* Subtle animated blink eyelids */}
        <g
          className="suspect-blink-lids"
          style={{ animationDelay: `${portrait.blinkDelaySec}s` }}
        >
          {px(9, 13, 3, 2, skin.base)}
          {px(9, 14, 3, 1, OUT)}
          {px(16, 13, 3, 2, skin.base)}
          {px(16, 14, 3, 1, OUT)}
        </g>

        {/* Glasses overlay if worn */}
        {renderGlasses(portrait)}

        {/* Tiny centered pixel nose */}
        {px(13, 15, 1, 1, skin.shade)}

        {/* Mustache for older gentleman preset */}
        {portrait.variant === 'mustache-tweed' && (
          <>
            {px(11, 16, 6, 1, OUT)}
            {px(11, 16, 6, 1, portrait.hair.hi)}
          </>
        )}

        {/* Subtle deadpan mouth */}
        {gender === 'female' ? px(12, 17, 4, 1, skin.lip) : px(12, 17, 4, 1, OUT)}

        {/* Slight stubble for beanie male */}
        {portrait.variant === 'beanie-parka' && (
          <>
            {px(10, 18, 1, 1, skin.shade)}
            {px(13, 18, 1, 1, skin.shade)}
            {px(16, 18, 1, 1, skin.shade)}
          </>
        )}

        {/* Front bangs / face-framing strands */}
        {renderHairFront(portrait)}
      </svg>
    </div>
  );
}
