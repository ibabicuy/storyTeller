"use client";

import { useEffect, useMemo, useState } from "react";
import { motion, AnimatePresence } from "motion/react";
import { AlertTriangle, Loader2 } from "lucide-react";

import type {
  CuratedRecordDetailResponse,
  CuratedRecordListItemResponse,
  CuratedRelationshipItem,
} from "../../lib/api/contracts";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/alert";
import { useMotionPreset } from "@/lib/motion/use-motion-preset";
import { panelVariants } from "@/lib/motion/variants";
import { ProjectRelationshipSection } from "./project-relationship-section";

type SaveState = "idle" | "dirty" | "saving" | "saved" | "error";

type ProjectCurationDetailProps = {
  detail: CuratedRecordDetailResponse | null;
  characterRecords: CuratedRecordListItemResponse[];
  isLoading: boolean;
  onSave: (payload: { canonicalName: string; summary: string; attributes: Record<string, unknown> }) => Promise<void>;
  onRelationshipSave: (relationshipId: string, payload: CuratedRelationshipItem) => Promise<void>;
  onRelationshipRemove: (relationshipId: string) => Promise<void>;
  onOpenMerge: () => void;
};

function parseRelationships(attributes: Record<string, unknown>): CuratedRelationshipItem[] {
  const raw = attributes.relationships;
  if (!Array.isArray(raw)) {
    return [];
  }
  return raw
    .filter((item): item is CuratedRelationshipItem => typeof item === "object" && item !== null)
    .map((item) => ({
      id: String(item.id ?? ""),
      targetName: String(item.targetName ?? ""),
      relationshipType: String(item.relationshipType ?? ""),
      summary: String(item.summary ?? ""),
    }));
}

export function ProjectCurationDetail({
  detail,
  characterRecords,
  isLoading,
  onSave,
  onRelationshipSave,
  onRelationshipRemove,
  onOpenMerge,
}: ProjectCurationDetailProps) {
  const [canonicalName, setCanonicalName] = useState("");
  const [summary, setSummary] = useState("");
  const [attributesText, setAttributesText] = useState("{}");
  const [saveState, setSaveState] = useState<SaveState>("idle");
  const [removeRelationshipId, setRemoveRelationshipId] = useState<string | null>(null);

  const variants = useMotionPreset(panelVariants);

  useEffect(() => {
    if (!detail) {
      setCanonicalName("");
      setSummary("");
      setAttributesText("{}");
      setSaveState("idle");
      return;
    }

    setCanonicalName(detail.canonicalName);
    setSummary(detail.summary ?? "");
    setAttributesText(JSON.stringify(detail.attributes, null, 2));
    setSaveState((current) => {
      if (current === "saving" || current === "dirty" || current === "saved") {
        return "saved";
      }
      return "idle";
    });
    setRemoveRelationshipId(null);
  }, [detail]);

  const relationships = useMemo(
    () => (detail ? parseRelationships(detail.attributes) : []),
    [detail],
  );

  useEffect(() => {
    if (!detail) {
      return;
    }

    if (
      canonicalName === detail.canonicalName &&
      summary === (detail.summary ?? "") &&
      attributesText === JSON.stringify(detail.attributes, null, 2)
    ) {
      return;
    }

    setSaveState("dirty");

    const timeoutId = window.setTimeout(() => {
      let parsedAttributes: Record<string, unknown>;
      try {
        parsedAttributes = JSON.parse(attributesText) as Record<string, unknown>;
      } catch {
        setSaveState("error");
        return;
      }

      setSaveState("saving");
      void onSave({
        canonicalName,
        summary,
        attributes: parsedAttributes,
      })
        .then(() => {
          setSaveState("saved");
        })
        .catch(() => {
          setSaveState("error");
        });
    }, 700);

    return () => {
      window.clearTimeout(timeoutId);
    };
  }, [attributesText, canonicalName, detail, onSave, summary]);

  if (isLoading) {
    return (
      <Card className="p-6 lg:p-8">
        <h3 className="text-[18px] font-semibold leading-[1.3] mb-4">Curation detail</h3>
        <div className="flex flex-col gap-4">
          <Skeleton className="h-10 w-full rounded-[var(--radius)]" />
          <Skeleton className="h-24 w-full rounded-[var(--radius)]" />
          <Skeleton className="h-10 w-1/3 rounded-[var(--radius)]" />
        </div>
      </Card>
    );
  }

  if (!detail) {
    return (
      <Card className="p-6 lg:p-8">
        <h3 className="text-[18px] font-semibold leading-[1.3]">Curation detail</h3>
        <p className="text-[15px] text-muted-foreground leading-[1.4] mt-2">
          Choose a character or event to inspect canonical values and evidence.
        </p>
      </Card>
    );
  }

  const saveStateBadge = (() => {
    switch (saveState) {
      case "dirty":
        return <Badge variant="outline">Unsaved changes</Badge>;
      case "saving":
        return (
          <Badge variant="secondary">
            <Loader2 className="mr-1 h-3 w-3 animate-spin" />
            Saving...
          </Badge>
        );
      case "saved":
        return <Badge variant="default">Saved</Badge>;
      case "error":
        return <Badge variant="destructive">Save failed</Badge>;
      default:
        return null;
    }
  })();

  return (
    <AnimatePresence mode="wait" initial={false}>
      <motion.div
        key={detail.recordId}
        data-curation-detail
        variants={variants}
        initial="hidden"
        animate="visible"
        exit="exit"
      >
        <Card className="p-6 lg:p-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-[18px] font-semibold leading-[1.3]">
                {detail.recordType === "character" ? "Character detail" : "Event detail"}
              </h3>
              <div className="flex items-center gap-2 mt-1">
                <span className="text-[15px] text-muted-foreground leading-[1.4]">
                  {detail.isCanonical ? "Canonical record" : "Extracted baseline"}
                </span>
                {saveStateBadge}
              </div>
            </div>
            {detail.recordType === "character" ? (
              <Button
                variant="outline"
                disabled={characterRecords.length < 2}
                onClick={onOpenMerge}
              >
                Merge
              </Button>
            ) : null}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="flex flex-col gap-4">
              <div className="flex flex-col gap-2">
                <Label htmlFor="curation-canonical-name">Canonical name</Label>
                <Input
                  id="curation-canonical-name"
                  value={canonicalName}
                  onChange={(event) => setCanonicalName(event.target.value)}
                />
              </div>

              <div className="flex flex-col gap-2">
                <Label htmlFor="curation-summary">Summary</Label>
                <Textarea
                  id="curation-summary"
                  value={summary}
                  onChange={(event) => setSummary(event.target.value)}
                />
              </div>

              <div className="flex flex-col gap-2">
                <Label htmlFor="curation-attributes">Attributes JSON</Label>
                <Textarea
                  id="curation-attributes"
                  value={attributesText}
                  onChange={(event) => setAttributesText(event.target.value)}
                  className="font-mono text-sm"
                />
              </div>

              <div className="flex gap-2">
                <Button onClick={() => {
                  let parsedAttributes: Record<string, unknown>;
                  try {
                    parsedAttributes = JSON.parse(attributesText) as Record<string, unknown>;
                  } catch {
                    setSaveState("error");
                    return;
                  }
                  setSaveState("saving");
                  void onSave({ canonicalName, summary, attributes: parsedAttributes })
                    .then(() => setSaveState("saved"))
                    .catch(() => setSaveState("error"));
                }}>
                  Save changes
                </Button>
                <Button variant="outline" onClick={() => {
                  if (detail) {
                    setCanonicalName(detail.canonicalName);
                    setSummary(detail.summary ?? "");
                    setAttributesText(JSON.stringify(detail.attributes, null, 2));
                    setSaveState("idle");
                  }
                }}>
                  Cancel
                </Button>
              </div>
            </div>

            <div className="flex flex-col gap-6">
              <section>
                <h4 className="text-[18px] font-semibold leading-[1.3] mb-3">Evidence</h4>
                {detail.evidence.length === 0 ? (
                  <p className="text-[15px] text-muted-foreground leading-[1.4]">No supporting evidence linked yet.</p>
                ) : (
                  <div className="flex flex-col gap-3">
                    {detail.evidence.map((item) => (
                      <Card key={item.evidenceLinkId} className="p-4 border-l-4 border-l-[var(--evidence-highlight)]">
                        <strong className="text-sm">{item.relationshipType}</strong>
                        <div className="text-[15px] text-muted-foreground leading-[1.4] mt-1">{item.excerptText}</div>
                      </Card>
                    ))}
                  </div>
                )}
              </section>

              {detail.recordType === "character" ? (
                <section>
                  <h4 className="text-[18px] font-semibold leading-[1.3] mb-3">Relationships</h4>
                  {relationships.length === 0 ? (
                    <p className="text-[15px] text-muted-foreground leading-[1.4]">No relationship claims to review yet.</p>
                  ) : (
                    <div className="flex flex-col gap-3">
                      {relationships.map((relationship) => (
                        <Card key={relationship.id} className="p-4">
                          <div className="flex flex-col gap-3">
                            <div className="flex flex-col gap-2">
                              <Label htmlFor={`target-${relationship.id}`}>Target</Label>
                              <Input
                                id={`target-${relationship.id}`}
                                defaultValue={relationship.targetName}
                                onBlur={(event) =>
                                  void onRelationshipSave(relationship.id, {
                                    ...relationship,
                                    targetName: event.target.value,
                                  })
                                }
                              />
                            </div>
                            <div className="flex flex-col gap-2">
                              <Label htmlFor={`type-${relationship.id}`}>Relationship type</Label>
                              <Input
                                id={`type-${relationship.id}`}
                                defaultValue={relationship.relationshipType}
                                onBlur={(event) =>
                                  void onRelationshipSave(relationship.id, {
                                    ...relationship,
                                    relationshipType: event.target.value,
                                  })
                                }
                              />
                            </div>
                            <div className="flex flex-col gap-2">
                              <Label htmlFor={`summary-${relationship.id}`}>Relationship summary</Label>
                              <Input
                                id={`summary-${relationship.id}`}
                                defaultValue={relationship.summary}
                                onBlur={(event) =>
                                  void onRelationshipSave(relationship.id, {
                                    ...relationship,
                                    summary: event.target.value,
                                  })
                                }
                              />
                            </div>
                            <div className="flex gap-2">
                              <Button
                                variant="outline"
                                onClick={() => setRemoveRelationshipId(relationship.id)}
                              >
                                Remove relationship
                              </Button>
                            </div>
                            {removeRelationshipId === relationship.id ? (
                              <Alert variant="default" className="border-[--border]">
                                <AlertTriangle className="h-4 w-4" />
                                <AlertTitle>Reject this record?</AlertTitle>
                                <AlertDescription>
                                  The record will be hidden from the atlas and marked rejected. You can restore it later from the curation workspace.
                                </AlertDescription>
                                <div className="mt-3 flex gap-2">
                                  <Button
                                    variant="destructive"
                                    onClick={() => void onRelationshipRemove(relationship.id)}
                                  >
                                    Reject record
                                  </Button>
                                  <Button
                                    variant="outline"
                                    onClick={() => setRemoveRelationshipId(null)}
                                  >
                                    Cancel
                                  </Button>
                                </div>
                              </Alert>
                            ) : null}
                          </div>
                        </Card>
                      ))}
                    </div>
                  )}
                </section>
              ) : null}

              {detail.recordType === "character" ? (
                <ProjectRelationshipSection
                  relationships={[]}
                  onEntityClick={() => {}}
                  onEvidenceClick={() => {}}
                />
              ) : null}
            </div>
          </div>

          {saveState === "error" ? (
            <Alert variant="destructive" className="mt-4">
              <AlertTriangle className="h-4 w-4" />
              <AlertTitle>Something went wrong</AlertTitle>
              <AlertDescription>
                Could not save changes. Retry, or refresh the page if the problem continues.
              </AlertDescription>
            </Alert>
          ) : null}
        </Card>
      </motion.div>
    </AnimatePresence>
  );
}
