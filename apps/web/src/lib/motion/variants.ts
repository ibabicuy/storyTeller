"use client";
import type { Variants } from "motion/react";
import { DUR, EASE_OUT } from "./tokens";

export const panelVariants: Variants = {
  hidden: { opacity: 0, y: 6 },
  visible: { opacity: 1, y: 0, transition: { duration: DUR.base, ease: EASE_OUT } },
  exit: { opacity: 0, y: -4, transition: { duration: DUR.fast, ease: EASE_OUT } },
};

export const tabContentVariants: Variants = {
  hidden: { opacity: 0, y: 4 },
  visible: { opacity: 1, y: 0, transition: { duration: DUR.base, ease: EASE_OUT } },
  exit: { opacity: 0, y: -4, transition: { duration: DUR.fast, ease: EASE_OUT } },
};

export const cardSelectVariants: Variants = {
  rest: { scale: 1 },
  press: { scale: 0.99, transition: { duration: 0.08 } },
  selected: { scale: 1.01, transition: { duration: DUR.fast, ease: EASE_OUT } },
};

export const listContainerVariants: Variants = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.04, delayChildren: 0.02 } },
};

export const listItemVariants: Variants = {
  hidden: { opacity: 0, y: 4 },
  visible: { opacity: 1, y: 0, transition: { duration: DUR.base, ease: EASE_OUT } },
};

export const drawerContentVariants: Variants = {
  hidden: { opacity: 0, x: 8 },
  visible: { opacity: 1, x: 0, transition: { duration: DUR.slow, ease: EASE_OUT } },
  exit: { opacity: 0, x: -4, transition: { duration: DUR.fast, ease: EASE_OUT } },
};
