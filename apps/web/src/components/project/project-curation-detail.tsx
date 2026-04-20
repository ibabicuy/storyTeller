"use client";

import { useEffect, useMemo, useState } from "react";

import type {
  CuratedRecordDetailResponse,
  CuratedRecordListItemResponse,
  CuratedRelationshipItem,
} from "../../lib/api/contracts";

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
      <section className="panel stack">
        <h3>Curation detail</h3>
        <p>Loading record detail...</p>
      </section>
    );
  }

  if (!detail) {
    return (
      <section className="panel stack">
        <h3>Curation detail</h3>
        <p className="muted">Choose a character or event to inspect canonical values and evidence.</p>
      </section>
    );
  }

  return (
    <section className="panel stack" aria-label="Curation detail">
      <div className="button-row">
        <div>
          <h3>{detail.recordType === "character" ? "Character detail" : "Event detail"}</h3>
          <div className="muted">
            {detail.isCanonical ? "Canonical record" : "Extracted baseline"} · save state: {saveState}
          </div>
        </div>
        {detail.recordType === "character" ? (
          <button
            className="button button--secondary"
            type="button"
            disabled={characterRecords.length < 2}
            onClick={onOpenMerge}
          >
            Merge duplicate
          </button>
        ) : null}
      </div>

      <div className="grid grid--two curation-grid">
        <div className="stack">
          <div className="field">
            <label htmlFor="curation-canonical-name">Canonical name</label>
            <input
              id="curation-canonical-name"
              value={canonicalName}
              onChange={(event) => setCanonicalName(event.target.value)}
            />
          </div>

          <div className="field">
            <label htmlFor="curation-summary">Summary</label>
            <textarea
              id="curation-summary"
              value={summary}
              onChange={(event) => setSummary(event.target.value)}
            />
          </div>

          <div className="field">
            <label htmlFor="curation-attributes">Attributes JSON</label>
            <textarea
              id="curation-attributes"
              value={attributesText}
              onChange={(event) => setAttributesText(event.target.value)}
            />
          </div>
        </div>

        <div className="stack">
          <section className="curation-evidence stack">
            <h4>Evidence</h4>
            {detail.evidence.length === 0 ? (
              <p className="muted">No supporting evidence linked yet.</p>
            ) : (
              detail.evidence.map((item) => (
                <article key={item.evidenceLinkId} className="curation-evidence-card">
                  <strong>{item.relationshipType}</strong>
                  <div>{item.excerptText}</div>
                </article>
              ))
            )}
          </section>

          {detail.recordType === "character" ? (
            <section className="stack">
              <h4>Relationships</h4>
              {relationships.length === 0 ? (
                <p className="muted">No relationship claims to review yet.</p>
              ) : (
                relationships.map((relationship) => (
                  <div key={relationship.id} className="curation-relationship-card stack">
                    <div className="field">
                      <label htmlFor={`target-${relationship.id}`}>Target</label>
                      <input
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
                    <div className="field">
                      <label htmlFor={`type-${relationship.id}`}>Relationship type</label>
                      <input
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
                    <div className="field">
                      <label htmlFor={`summary-${relationship.id}`}>Relationship summary</label>
                      <input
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
                    <div className="button-row">
                      <button
                        className="button button--secondary"
                        type="button"
                        onClick={() => setRemoveRelationshipId(relationship.id)}
                      >
                        Remove relationship
                      </button>
                    </div>
                    {removeRelationshipId === relationship.id ? (
                      <div className="curation-inline-confirm stack">
                        <p>Confirm removing this relationship claim?</p>
                        <div className="button-row">
                          <button
                            className="button"
                            type="button"
                            onClick={() => void onRelationshipRemove(relationship.id)}
                          >
                            Confirm removal
                          </button>
                          <button
                            className="button button--secondary"
                            type="button"
                            onClick={() => setRemoveRelationshipId(null)}
                          >
                            Keep it
                          </button>
                        </div>
                      </div>
                    ) : null}
                  </div>
                ))
              )}
            </section>
          ) : null}
        </div>
      </div>
    </section>
  );
}
