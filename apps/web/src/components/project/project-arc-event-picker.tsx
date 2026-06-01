"use client";

import { useEffect, useRef, useState } from "react";
import { Check } from "lucide-react";

import type { ArcResponse } from "../../lib/api/contracts";
import { addEventToArc } from "../../lib/api/projects";
import { Input } from "@/components/ui/input";

type ProjectArcEventPickerProps = {
  projectId: string;
  arcId: string;
  allEvents: Array<{ recordId: string; canonicalName: string }>;
  memberEventIds: Set<string>;
  onEventAdded: (updatedArc: ArcResponse) => void;
  onClose: () => void;
};

export function ProjectArcEventPicker({
  projectId,
  arcId,
  allEvents,
  memberEventIds,
  onEventAdded,
  onClose,
}: ProjectArcEventPickerProps) {
  const [search, setSearch] = useState("");
  const [error, setError] = useState<string | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const filtered = search.trim()
    ? allEvents.filter((e) =>
        e.canonicalName.toLowerCase().includes(search.toLowerCase()),
      )
    : allEvents;

  // Outside-click detection
  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        onClose();
      }
    }
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, [onClose]);

  // Escape key closes picker
  useEffect(() => {
    function handleKeyDown(e: KeyboardEvent) {
      if (e.key === "Escape") {
        onClose();
      }
    }
    document.addEventListener("keydown", handleKeyDown);
    return () => document.removeEventListener("keydown", handleKeyDown);
  }, [onClose]);

  // Auto-focus input on mount
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  async function handleSelect(eventId: string) {
    if (memberEventIds.has(eventId)) return;
    setError(null);

    try {
      const updatedArc = await addEventToArc(projectId, arcId, { eventId });
      onEventAdded(updatedArc);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to add event.";
      if (message.includes("409") || message.toLowerCase().includes("already")) {
        setError("Already a member");
      } else {
        setError(message);
      }
    }
  }

  return (
    <div ref={containerRef} className="relative w-full max-w-sm">
      <Input
        ref={inputRef}
        role="combobox"
        aria-expanded={true}
        aria-haspopup="listbox"
        autoComplete="off"
        placeholder="Search events..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className="text-sm"
      />

      {error ? (
        <div className="mt-1 text-xs text-destructive">{error}</div>
      ) : null}

      <ul
        role="listbox"
        className="absolute z-50 mt-1 w-full max-h-56 overflow-y-auto rounded-md border border-border bg-background shadow-md"
      >
        {filtered.length === 0 ? (
          <li className="px-3 py-2 text-sm text-muted-foreground">No events found.</li>
        ) : (
          filtered.map((event) => {
            const isMember = memberEventIds.has(event.recordId);
            return (
              <li
                key={event.recordId}
                role="option"
                aria-selected={isMember}
                className={
                  "flex items-center gap-2 px-3 py-2 text-sm " +
                  (isMember
                    ? "text-muted-foreground bg-muted/30 cursor-default"
                    : "cursor-pointer hover:bg-accent hover:text-accent-foreground")
                }
                style={isMember ? { pointerEvents: "none" } : undefined}
                onMouseDown={(e) => {
                  e.preventDefault();
                  void handleSelect(event.recordId);
                }}
              >
                {isMember ? (
                  <Check className="h-3.5 w-3.5 shrink-0 text-muted-foreground" />
                ) : (
                  <span className="w-3.5 shrink-0" />
                )}
                <span className="truncate">{event.canonicalName}</span>
              </li>
            );
          })
        )}
      </ul>
    </div>
  );
}
