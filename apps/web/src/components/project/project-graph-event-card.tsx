'use client';

import type { ExplorationTimelineItemResponse } from '../../lib/api/contracts';

interface ProjectGraphEventCardProps {
  event: ExplorationTimelineItemResponse | null;
}

export function ProjectGraphEventCard({ event }: ProjectGraphEventCardProps) {
  if (!event) return null;
  return (
    <div className="rounded-[var(--radius)] border border-border bg-card p-5 grid gap-3">
      <div className="flex items-start justify-between gap-2">
        <h3 className="text-base font-semibold leading-tight">{event.canonicalName}</h3>
        {event.orderLabel ? (
          <span className="inline-flex items-center rounded-full border border-border px-2.5 py-0.5 text-xs font-medium">
            {event.orderLabel}
          </span>
        ) : null}
      </div>
      {event.summary ? (
        <p className="text-sm text-muted-foreground">{event.summary}</p>
      ) : null}
      {event.locationName ? (
        <div className="text-sm">
          <span className="text-muted-foreground">Location: </span>
          <span>{event.locationName}</span>
        </div>
      ) : null}
      {event.participants.length > 0 ? (
        <div className="text-sm">
          <span className="text-muted-foreground">Participants: </span>
          <span>{event.participants.join(', ')}</span>
        </div>
      ) : null}
      <div className="text-xs text-muted-foreground">
        {event.evidenceCount} evidence item{event.evidenceCount !== 1 ? 's' : ''}
      </div>
    </div>
  );
}
