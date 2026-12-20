import type { TimelineEvent } from '../../types/case';

interface TimelineTabProps {
  events: TimelineEvent[];
}

// Converts a 24-hour "HH:MM" string (e.g. "21:00") to 12-hour format ("9:00 PM")
// for display, leaving non-matching strings unchanged.
function formatTime12Hour(time: string): string {
  const match = /^(\d{1,2}):(\d{2})$/.exec(time.trim());
  if (!match) return time;

  const hours24 = Number(match[1]);
  const minutes = match[2];
  if (hours24 < 0 || hours24 > 23 || Number(minutes) > 59) return time;

  const period = hours24 >= 12 ? 'PM' : 'AM';
  const hours12 = hours24 % 12 || 12;
  return `${hours12}:${minutes} ${period}`;
}

export function TimelineTab({ events }: TimelineTabProps) {
  if (events.length === 0) {
    return (
      <div className="border-2 border-dashed border-wood-500 bg-espresso-800/80 p-8 text-center font-mono text-xs uppercase tracking-wider text-parchment-300">
        No timeline events logged yet.
      </div>
    );
  }

  const sortedEvents = [...events].sort((a, b) => a.time.localeCompare(b.time));

  return (
    <div className="animate-page-in notebook-paper p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b-2 border-[#c9b084] pb-2">
        <h2 className="font-pixel text-2xl font-bold text-[#261811]">Case Timeline</h2>
        <span className="font-typewriter text-xs text-[#634636]">
          Chronological crime events
        </span>
      </div>

      <ol className="relative space-y-4 border-l-4 border-[#6d3cd4] pl-6">
        {sortedEvents.map((event, idx) => (
          <li
            key={event.event_id}
            style={{ animationDelay: `${idx * 60}ms` }}
            className="animate-card-pop relative"
          >
            <span
              aria-hidden="true"
              className="absolute -left-[33px] top-4 flex h-4 w-4 items-center justify-center rounded-full border-2 border-[#f7eed6] bg-[#6d3cd4]"
            />

            <article className="border-2 border-[#b99b6d] bg-[#faf3e1] p-4 shadow-sm transition-colors hover:border-[#6d3cd4]">
              <div className="flex flex-wrap items-center gap-2 font-mono">
                <span className="border border-[#5a3b24] bg-[#261811] px-2 py-0.5 text-xs font-bold text-[#f5cb73]">
                  {formatTime12Hour(event.time)}
                </span>
                <span className="border border-emerald-700 bg-emerald-100 px-2 py-0.5 text-xs font-bold uppercase tracking-wider text-emerald-900">
                  {event.location}
                </span>
                <span className="ml-auto text-[11px] uppercase tracking-wider text-[#634636]">
                  #{event.event_id}
                </span>
              </div>

              <p className="mt-2.5 font-typewriter text-base font-medium text-[#261811]">
                {event.description}
              </p>
            </article>
          </li>
        ))}
      </ol>
    </div>
  );
}
