"use client";
import { useReducedMotion } from "motion/react";
import type { Variants } from "motion/react";
import { REDUCED_DUR } from "./tokens";

export function useMotionPreset(variants: Variants): Variants {
  const shouldReduce = useReducedMotion();
  if (!shouldReduce) return variants;
  return {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { duration: REDUCED_DUR } },
    exit: { opacity: 0, transition: { duration: REDUCED_DUR } },
    rest: { opacity: 1 },
    selected: { opacity: 1 },
    press: { opacity: 1 },
  };
}
