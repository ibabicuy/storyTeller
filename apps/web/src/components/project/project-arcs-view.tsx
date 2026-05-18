"use client";

import { useCallback, useEffect, useState } from "react";
import { motion, AnimatePresence } from "motion/react";
import { Layers, Loader2, Plus } from "lucide-react";

import type { ArcListItemResponse, ArcResponse } from "../../lib/api/contracts";
import {
  createArc,
  deleteArc,
  getArc,
  listArcs,
  removeEventFromArc,
  updateArc,
} from "../../lib/api/projects";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useMotionPreset } from "@/lib/motion/use-motion-preset";
import { listContainerVariants, listItemVariants } from "@/lib/motion/variants";
import { ProjectArcCard } from "./project-arc-card";
import { ProjectArcEventPicker } from "./project-arc-event-picker";

type ProjectArcsViewProps = {
  projectId: string;
  allProjectEvents: Array<{ recordId: string; canonicalName: string }>;
};

export function ProjectArcsView({ projectId, allProjectEvents }: ProjectArcsViewProps) {
  const [arcList, setArcList] = useState<ArcListItemResponse[]>([]);
  const [arcDetails, setArcDetails] = useState<Map<string, ArcResponse>>(new Map());
  const [expandedArcId, setExpandedArcId] = useState<string | null>(null);
  const [createState, setCreateState] = useState<"idle" | "creating">("idle");
  const [newArcName, setNewArcName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [pickerArcId, setPickerArcId] = useState<string | null>(null);

  const containerVariants = useMotionPreset(listContainerVariants);
  const itemVariants = useMotionPreset(listItemVariants);

  const fetchArcList = useCallback(async () => {
    try {
      const arcs = await listArcs(projectId);
      setArcList(arcs);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load arcs.");
    }
  }, [projectId]);

  useEffect(() => {
    setIsLoading(true);
    void fetchArcList().finally(() => setIsLoading(false));
  }, [fetchArcList]);

  useEffect(() => {
    if (!expandedArcId) return;
    if (arcDetails.has(expandedArcId)) return;

    void getArc(projectId, expandedArcId)
      .then((detail) => {
        setArcDetails((prev) => {
          const next = new Map(prev);
          next.set(detail.arcId, detail);
          return next;
        });
      })
      .catch((err) => {
        setError(err instanceof Error ? err.message : "Failed to load arc details.");
      });
  }, [expandedArcId, arcDetails, projectId]);

  async function handleCreate() {
    const trimmed = newArcName.trim();
    if (trimmed.length === 0) return;

    try {
      await createArc(projectId, { name: trimmed });
      setNewArcName("");
      setCreateState("idle");
      await fetchArcList();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create arc.");
    }
  }

  async function handleRename(arcId: string, name: string) {
    try {
      await updateArc(projectId, arcId, { name });
      setArcDetails((prev) => {
        const next = new Map(prev);
        const existing = next.get(arcId);
        if (existing) {
          next.set(arcId, { ...existing, name });
        }
        return next;
      });
      await fetchArcList();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to rename arc.");
    }
  }

  async function handleDelete(arcId: string) {
    try {
      await deleteArc(projectId, arcId);
      setArcDetails((prev) => {
        const next = new Map(prev);
        next.delete(arcId);
        return next;
      });
      if (expandedArcId === arcId) {
        setExpandedArcId(null);
      }
      await fetchArcList();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete arc.");
    }
  }

  async function handleEventRemoved(arcId: string, eventId: string) {
    try {
      const updated = await removeEventFromArc(projectId, arcId, eventId);
      setArcDetails((prev) => {
        const next = new Map(prev);
        next.set(arcId, updated);
        return next;
      });
      await fetchArcList();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to remove event.");
    }
  }

  function handleEventAdded(arcId: string, updatedArc: ArcResponse) {
    setArcDetails((prev) => {
      const next = new Map(prev);
      next.set(arcId, updatedArc);
      return next;
    });
    void fetchArcList();
  }

  function toggleExpand(arcId: string) {
    setExpandedArcId((prev) => (prev === arcId ? null : arcId));
    setPickerArcId(null);
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <Loader2 className="h-5 w-5 animate-spin text-muted-foreground" />
        <span className="ml-2 text-[15px] text-muted-foreground">Loading arcs...</span>
      </div>
    );
  }

  return (
    <section className="flex flex-col gap-4" aria-label="Story arcs">
      {error ? (
        <div className="rounded-md border border-destructive/50 bg-destructive/5 px-4 py-3 text-sm text-destructive">
          {error}
        </div>
      ) : null}

      {/* Create form */}
      <div className="flex items-center gap-2">
        {createState === "idle" ? (
          <Button
            variant="outline"
            size="sm"
            onClick={() => setCreateState("creating")}
          >
            <Plus className="mr-1 h-4 w-4" />
            New arc
          </Button>
        ) : (
          <form
            className="flex items-center gap-2 flex-1"
            onSubmit={(e) => {
              e.preventDefault();
              void handleCreate();
            }}
          >
            <Input
              value={newArcName}
              onChange={(e) => setNewArcName(e.target.value)}
              maxLength={200}
              placeholder="Arc name..."
              autoFocus
              className="max-w-xs"
            />
            <Button
              type="submit"
              size="sm"
              disabled={newArcName.trim().length === 0}
            >
              Create
            </Button>
            <button
              type="button"
              onClick={() => {
                setCreateState("idle");
                setNewArcName("");
              }}
              className="text-sm text-muted-foreground hover:text-foreground underline underline-offset-2"
            >
              Cancel
            </button>
          </form>
        )}
      </div>

      {/* Empty state */}
      {arcList.length === 0 && createState === "idle" ? (
        <div className="flex flex-col items-center justify-center py-16 text-center">
          <Layers className="h-10 w-10 text-muted-foreground/50 mb-3" />
          <h3 className="text-[18px] font-semibold leading-[1.3] mb-1">No arcs yet</h3>
          <p className="text-[15px] text-muted-foreground leading-[1.4] max-w-sm">
            Story arcs are extracted automatically during processing, or you can create one manually.
          </p>
        </div>
      ) : null}

      {/* Arc list */}
      {arcList.length > 0 ? (
        <ScrollArea className="max-h-[600px]">
          <motion.div
            variants={containerVariants}
            initial="hidden"
            animate="visible"
            className="flex flex-col gap-3"
          >
            <AnimatePresence mode="popLayout">
              {arcList.map((arc) => (
                <motion.div
                  key={arc.arcId}
                  variants={itemVariants}
                  layout
                >
                  <ProjectArcCard
                    arc={arc}
                    arcDetail={arcDetails.get(arc.arcId)}
                    isExpanded={expandedArcId === arc.arcId}
                    onToggleExpand={() => toggleExpand(arc.arcId)}
                    onExpanded={() => setExpandedArcId(arc.arcId)}
                    onRenamed={(name) => void handleRename(arc.arcId, name)}
                    onDeleted={() => void handleDelete(arc.arcId)}
                    onEventRemoved={(eventId) => void handleEventRemoved(arc.arcId, eventId)}
                    onAddEventsClick={() =>
                      setPickerArcId((prev) => (prev === arc.arcId ? null : arc.arcId))
                    }
                    projectId={projectId}
                  />
                  {pickerArcId === arc.arcId && expandedArcId === arc.arcId ? (
                    <div className="mt-2 ml-4">
                      <ProjectArcEventPicker
                        projectId={projectId}
                        arcId={arc.arcId}
                        allEvents={allProjectEvents}
                        memberEventIds={
                          new Set(
                            (arcDetails.get(arc.arcId)?.events ?? []).map((e) => e.eventId),
                          )
                        }
                        onEventAdded={(updatedArc) => handleEventAdded(arc.arcId, updatedArc)}
                        onClose={() => setPickerArcId(null)}
                      />
                    </div>
                  ) : null}
                </motion.div>
              ))}
            </AnimatePresence>
          </motion.div>
        </ScrollArea>
      ) : null}
    </section>
  );
}
