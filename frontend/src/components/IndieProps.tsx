import type { GameMode } from '../types/case';

export function MagnifyingGlassBadge() {
  return (
    <svg
      viewBox="0 0 40 40"
      className="h-10 w-10 shrink-0 drop-shadow-[0_2px_3px_rgba(0,0,0,0.65)]"
    >
      {/* Brass rim */}
      <circle cx="16" cy="16" r="10.5" fill="#c98c2b" stroke="#24130b" strokeWidth="2.4" />
      {/* Glass lens */}
      <circle cx="16" cy="16" r="7.5" fill="#f3e5c7" stroke="#6b4028" strokeWidth="1.4" />
      {/* Specular highlight */}
      <path d="M11.5 13.5 A5.5 5.5 0 0 1 16 10.5" fill="none" stroke="#fffaf0" strokeWidth="2" strokeLinecap="round" />
      {/* Brass collar & mahogany handle */}
      <line x1="23.5" y1="23.5" x2="26.5" y2="26.5" stroke="#d99b38" strokeWidth="4.6" strokeLinecap="round" />
      <line x1="25.5" y1="25.5" x2="34.5" y2="34.5" stroke="#24130b" strokeWidth="6.2" strokeLinecap="round" />
      <line x1="25.5" y1="25.5" x2="34.5" y2="34.5" stroke="#6b4028" strokeWidth="3.6" strokeLinecap="round" />
    </svg>
  );
}

export function BankersLampProp() {
  return (
    <div className="relative flex flex-col items-center">
      {/* Warm light cone */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -top-6 -left-10 h-80 w-80 rounded-full"
        style={{
          background:
            'radial-gradient(circle at 46% 35%, rgba(255, 206, 102, 0.34) 0%, rgba(232, 168, 56, 0.14) 42%, transparent 72%)',
        }}
      />
      <svg
        viewBox="0 0 180 230"
        aria-hidden="true"
        className="relative z-10 w-44 sm:w-52 drop-shadow-[0_8px_12px_rgba(0,0,0,0.65)]"
        shapeRendering="crispEdges"
      >
        {/* Base */}
        <ellipse cx="78" cy="212" rx="46" ry="10" fill="#7d5318" stroke="#24130b" strokeWidth="3" />
        <ellipse cx="78" cy="208" rx="34" ry="7" fill="#b88435" stroke="#24130b" strokeWidth="2" />
        {/* Brass stem & arm */}
        <rect x="72" y="92" width="11" height="116" fill="#a87424" stroke="#24130b" strokeWidth="2.5" />
        <rect x="75" y="94" width="3" height="112" fill="#e8b85a" />
        <path d="M77 92 C77 58 98 48 112 50" fill="none" stroke="#a87424" strokeWidth="10" />
        <path d="M77 92 C77 58 98 48 112 50" fill="none" stroke="#24130b" strokeWidth="2.5" />
        {/* Amber glass shade */}
        <path
          d="M52 54 L144 54 L154 88 L42 88 Z"
          fill="#e89a25"
          stroke="#24130b"
          strokeWidth="3"
        />
        <path d="M58 58 L138 58 L144 74 L52 74 Z" fill="#f7c252" />
        <rect x="66" y="61" width="54" height="5" fill="#fde68a" />
        {/* Glowing bulb rim */}
        <ellipse cx="98" cy="88" rx="48" ry="6" fill="#fef3c7" stroke="#7d5318" strokeWidth="2" />
        <circle cx="98" cy="86" r="11" fill="#fffbeb" />
        {/* Pull chain */}
        <line x1="126" y1="88" x2="126" y2="128" stroke="#d99b38" strokeWidth="2.5" strokeDasharray="3 2" />
        <circle cx="126" cy="132" r="4" fill="#e8b85a" stroke="#24130b" strokeWidth="1.5" />
      </svg>
    </div>
  );
}

export function CoffeeMugProp() {
  return (
    <svg
      viewBox="0 0 88 88"
      aria-hidden="true"
      className="relative z-10 h-20 w-20 drop-shadow-[0_6px_8px_rgba(0,0,0,0.65)]"
      shapeRendering="crispEdges"
    >
      {/* Steam */}
      <path d="M30 22 Q26 14 33 8 Q38 3 34 0" stroke="#f5e9cf" strokeOpacity="0.4" strokeWidth="3" fill="none" />
      <path d="M44 20 Q40 12 47 6" stroke="#f5e9cf" strokeOpacity="0.32" strokeWidth="2.5" fill="none" />
      {/* Handle */}
      <path d="M56 38 H66 Q72 38 72 46 V54 Q72 62 66 62 H56" fill="none" stroke="#d8c39b" strokeWidth="6" />
      <path d="M56 38 H66 Q72 38 72 46 V54 Q72 62 66 62 H56" fill="none" stroke="#24130b" strokeWidth="2" />
      {/* Mug body */}
      <rect x="20" y="30" width="38" height="44" rx="4" fill="#eadbc0" stroke="#24130b" strokeWidth="3" />
      <rect x="24" y="34" width="10" height="36" fill="#f9f1e2" />
      {/* Coffee top */}
      <ellipse cx="39" cy="34" rx="16" ry="4" fill="#3a2014" stroke="#24130b" strokeWidth="1.5" />
    </svg>
  );
}

export function CorkboardBackdrop() {
  return (
    <div
      aria-hidden="true"
      className="pointer-events-none relative hidden h-64 w-[430px] border-[8px] border-[#422514] bg-[#8b6039] shadow-[0_14px_28px_rgba(0,0,0,0.6)] lg:block"
      style={{
        backgroundImage:
          'radial-gradient(rgba(36, 19, 11, 0.16) 1px, transparent 1px), linear-gradient(180deg, #986b42 0%, #7d5431 100%)',
        backgroundSize: '12px 12px, 100% 100%',
      }}
    >
      {/* Red Yarn SVG */}
      <svg viewBox="0 0 420 240" className="absolute inset-0 h-full w-full">
        <line x1="70" y1="36" x2="210" y2="95" stroke="#a62626" strokeWidth="2.5" />
        <line x1="210" y1="95" x2="340" y2="48" stroke="#a62626" strokeWidth="2.5" />
        <line x1="210" y1="95" x2="195" y2="165" stroke="#a62626" strokeWidth="2.5" />
        <line x1="195" y1="165" x2="325" y2="180" stroke="#a62626" strokeWidth="2.5" />
        <line x1="340" y1="48" x2="325" y2="180" stroke="#a62626" strokeWidth="2" />
        {/* Pins */}
        <circle cx="70" cy="36" r="5" fill="#dc2626" stroke="#450a0a" strokeWidth="1.5" />
        <circle cx="210" cy="95" r="5" fill="#dc2626" stroke="#450a0a" strokeWidth="1.5" />
        <circle cx="340" cy="48" r="5" fill="#dc2626" stroke="#450a0a" strokeWidth="1.5" />
        <circle cx="195" cy="165" r="5" fill="#dc2626" stroke="#450a0a" strokeWidth="1.5" />
        <circle cx="325" cy="180" r="5" fill="#dc2626" stroke="#450a0a" strokeWidth="1.5" />
      </svg>

      {/* Pinned clippings & Polaroids */}
      <div className="absolute left-5 top-4 w-24 -rotate-3 border border-[#6b492c] bg-[#f2e4c9] p-1.5 shadow">
        <div className="h-1.5 w-14 bg-[#634636]/40 mb-1" />
        <div className="h-1 w-18 bg-[#634636]/30 mb-1" />
        <div className="h-1 w-12 bg-[#634636]/30" />
      </div>

      <div className="absolute left-36 top-14 w-24 rotate-2 border border-[#6b492c] bg-[#f5efe0] p-1.5 shadow">
        <div className="h-14 w-full bg-[#3d2b22]" />
        <div className="mt-1 h-1.5 w-12 bg-[#634636]/40" />
      </div>

      <div className="absolute right-6 top-6 w-28 rotate-1 border border-[#6b492c] bg-[#ead8b7] p-2 shadow">
        <div className="mb-1 h-2 w-16 bg-[#261811]/70" />
        <div className="grid grid-cols-2 gap-1">
          <div className="h-10 bg-[#785235]/50" />
          <div className="space-y-1">
            <div className="h-1.5 bg-[#634636]/40" />
            <div className="h-1.5 bg-[#634636]/40" />
            <div className="h-1.5 bg-[#634636]/40" />
          </div>
        </div>
      </div>

      <div className="absolute bottom-4 right-14 w-24 -rotate-2 border border-[#6b492c] bg-[#f5efe0] p-1.5 shadow">
        <div className="h-12 w-full bg-[#4a3428]" />
        <div className="mt-1 h-1.5 w-14 bg-[#634636]/40" />
      </div>
    </div>
  );
}

export function FountainPenAndStampProp() {
  return (
    <svg
      viewBox="0 0 210 110"
      aria-hidden="true"
      className="w-48 drop-shadow-[0_6px_10px_rgba(0,0,0,0.6)]"
      shapeRendering="crispEdges"
    >
      {/* Loose paper stack */}
      <polygon points="15,60 115,48 135,88 30,100" fill="#d8c39b" stroke="#24130b" strokeWidth="2" />
      <polygon points="24,52 128,44 146,82 40,94" fill="#f2e4c9" stroke="#24130b" strokeWidth="2" />
      <line x1="42" y1="62" x2="108" y2="56" stroke="#634636" strokeOpacity="0.4" strokeWidth="2" />
      <line x1="46" y1="70" x2="114" y2="64" stroke="#634636" strokeOpacity="0.4" strokeWidth="2" />
      {/* Fountain pen */}
      <g transform="rotate(-14 90 74)">
        <rect x="42" y="68" width="76" height="9" rx="3" fill="#4b2b19" stroke="#24130b" strokeWidth="2" />
        <rect x="74" y="68" width="6" height="9" fill="#d99b38" />
        <polygon points="42,69 26,72.5 42,76" fill="#e8b85a" stroke="#24130b" strokeWidth="1.5" />
      </g>
      {/* Brass desk stamp */}
      <rect x="148" y="62" width="44" height="12" rx="2" fill="#8c5a37" stroke="#24130b" strokeWidth="2" />
      <rect x="152" y="72" width="36" height="5" fill="#d99b38" stroke="#24130b" strokeWidth="1.5" />
      <rect x="165" y="42" width="10" height="20" fill="#a87424" stroke="#24130b" strokeWidth="2" />
      <circle cx="170" cy="36" r="10" fill="#d99b38" stroke="#24130b" strokeWidth="2" />
    </svg>
  );
}

export function DeskCardIcon({ kind }: { kind: GameMode }) {
  if (kind === 'murder') {
    return (
      <svg viewBox="0 0 44 40" className="mx-auto h-11 w-12" shapeRendering="crispEdges">
        {/* Pixel crime-scene dagger */}
        <polygon points="33,6 37,10 21,26 17,22" fill="#e6dcc6" stroke="#261811" strokeWidth="2" />
        <line x1="33" y1="9" x2="21" y2="21" stroke="#fff8e8" strokeWidth="1.5" />
        {/* Brass crossguard & mahogany hilt */}
        <rect x="13" y="21" width="10" height="4" transform="rotate(45 18 23)" fill="#d99b38" stroke="#261811" strokeWidth="1.8" />
        <polygon points="15,24 19,28 12,35 8,31" fill="#5a3623" stroke="#261811" strokeWidth="2" />
        <circle cx="9" cy="34" r="2.2" fill="#c98c2b" stroke="#261811" strokeWidth="1.5" />
        {/* Crimson evidence drops */}
        <circle cx="33" cy="24" r="3" fill="#b83a2d" stroke="#261811" strokeWidth="1.5" />
        <circle cx="28" cy="31" r="2" fill="#b83a2d" stroke="#261811" strokeWidth="1.3" />
      </svg>
    );
  }
  if (kind === 'theft') {
    return (
      <svg viewBox="0 0 44 40" className="mx-auto h-11 w-12" shapeRendering="crispEdges">
        <rect x="7" y="16" width="18" height="16" rx="2" fill="#c98c2b" stroke="#261811" strokeWidth="2.2" />
        <path d="M11 16 V10 A5 5 0 0 1 21 10 V16" fill="none" stroke="#261811" strokeWidth="3" />
        <circle cx="16" cy="24" r="2.2" fill="#261811" />
        <polygon points="27,18 37,18 40,23 32,33 24,23" fill="#f5efe0" stroke="#261811" strokeWidth="2" />
        <line x1="25" y1="23" x2="39" y2="23" stroke="#785235" strokeWidth="1.5" />
      </svg>
    );
  }
  return (
    <svg viewBox="0 0 44 40" className="mx-auto h-11 w-12" shapeRendering="crispEdges">
      {/* Missing person pinned flyer */}
      <rect x="10" y="5" width="24" height="30" rx="1.5" fill="#f5efe0" stroke="#261811" strokeWidth="2.2" />
      <circle cx="22" cy="7" r="2.4" fill="#b83a2d" stroke="#261811" strokeWidth="1.4" />
      {/* Silhouette portrait box */}
      <rect x="14" y="11" width="16" height="14" fill="#d8c39b" stroke="#634636" strokeWidth="1.4" />
      <circle cx="22" cy="16" r="3" fill="#3d2316" />
      <path d="M16 25 C16 21 28 21 28 25" fill="#3d2316" />
      {/* Question badge */}
      <circle cx="33" cy="29" r="6" fill="#d99b38" stroke="#261811" strokeWidth="1.8" />
      <text x="30.5" y="32.5" fill="#261811" fontSize="9.5" fontWeight="bold" fontFamily="monospace">
        ?
      </text>
      {/* Caption lines */}
      <line x1="14" y1="29" x2="24" y2="29" stroke="#634636" strokeWidth="1.8" />
      <line x1="14" y1="32" x2="22" y2="32" stroke="#634636" strokeWidth="1.5" />
    </svg>
  );
}
