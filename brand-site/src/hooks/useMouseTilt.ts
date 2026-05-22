"use client";

import { useEffect, type RefObject } from "react";

export default function useMouseTilt<T extends HTMLElement>(
  ref: RefObject<T | null>,
  enabled = true
) {
  useEffect(() => {
    const node = ref.current;
    if (!node || !enabled) return;

    const handleMove = (event: MouseEvent) => {
      const rect = node.getBoundingClientRect();
      const px = (event.clientX - rect.left) / rect.width - 0.5;
      const py = (event.clientY - rect.top) / rect.height - 0.5;

      node.style.transform = `rotateX(${(-py * 2.4).toFixed(2)}deg) rotateY(${(px * 3.2).toFixed(2)}deg) translateY(-4px)`;
    };

    const reset = () => {
      node.style.transform = "";
    };

    node.addEventListener("mousemove", handleMove);
    node.addEventListener("mouseleave", reset);

    return () => {
      node.removeEventListener("mousemove", handleMove);
      node.removeEventListener("mouseleave", reset);
    };
  }, [enabled, ref]);
}
