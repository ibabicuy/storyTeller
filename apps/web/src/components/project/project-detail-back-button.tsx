"use client";

import { ArrowLeft } from "lucide-react";

import { Button } from "@/components/ui/button";

type ProjectDetailBackButtonProps = {
  onClick: () => void;
};

export function ProjectDetailBackButton({ onClick }: ProjectDetailBackButtonProps) {
  return (
    <Button
      variant="ghost"
      size="sm"
      onClick={onClick}
      aria-label="Go back to previous entity"
    >
      <ArrowLeft className="mr-2 h-4 w-4" />Back</Button>
  );
}
