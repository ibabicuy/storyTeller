"use client";

type ProjectDetailBackButtonProps = {
  onClick: () => void;
};

export function ProjectDetailBackButton({ onClick }: ProjectDetailBackButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label="Go back to previous entity"
      style={{
        color: "var(--accent)",
        background: "transparent",
        border: "none",
        cursor: "pointer",
        fontSize: "0.95rem",
        padding: "4px 0",
      }}
    >
      {"\u2190 Back"}
    </button>
  );
}
