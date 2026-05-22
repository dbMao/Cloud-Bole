"use client";

import { useEffect, type RefObject } from "react";

export default function useParallaxLayers(
  containerRef: RefObject<HTMLElement | null>,
  enabled: boolean
) {
  useEffect(() => {
    const container = containerRef.current;
    if (!container || !enabled) return;

    const layers = Array.from(container.querySelectorAll<HTMLElement>("[data-parallax]"));
    if (!layers.length) return;

    const handleMove = (event: MouseEvent) => {
      const rect = container.getBoundingClientRect();
      const px = (event.clientX - rect.left) / rect.width - 0.5;
      const py = (event.clientY - rect.top) / rect.height - 0.5;

      layers.forEach((layer) => {
        const depth = Number(layer.dataset.parallax || 1);
        layer.style.transform = `translate3d(${(px * depth * 18).toFixed(2)}px, ${(py * depth * 12).toFixed(2)}px, 0)`;
      });
    };

    const reset = () => {
      layers.forEach((layer) => {
        layer.style.transform = "";
      });
    };

    container.addEventListener("mousemove", handleMove);
    container.addEventListener("mouseleave", reset);

    return () => {
      container.removeEventListener("mousemove", handleMove);
      container.removeEventListener("mouseleave", reset);
    };
  }, [containerRef, enabled]);
}
