"use client";

import { usePathname } from "next/navigation";
import { AnimatePresence, motion } from "motion/react";

// Page-level crossfade between routes so the shell Card doesn't snap
// vertically when navigating between a short page (e.g. /projects) and a
// tall one (e.g. /projects/{id}). The outgoing route fades out while the
// incoming one fades in on the same pathname key. Opacity-only — no
// translate — so the Card geometry doesn't compound the motion.
export default function Template({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  return (
    <AnimatePresence mode="wait" initial={false}>
      <motion.div
        key={pathname ?? "root"}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        transition={{ duration: 0.32, ease: [0.22, 1, 0.36, 1] }}
      >
        {children}
      </motion.div>
    </AnimatePresence>
  );
}
