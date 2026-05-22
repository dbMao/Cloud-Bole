"use client";

import { useEffect, type RefObject } from "react";
import gsap from "gsap";

export default function useHorizontalReveal(
  ref: RefObject<HTMLElement | null>,
  trigger: string | number,
  enabled: boolean,
  direction: "left" | "right" = "right"
) {
  useEffect(() => {
    if (!enabled || !ref.current) return;

    const offset = direction === "right" ? 52 : -52;

    gsap.fromTo(
      ref.current,
      {
        opacity: 0,
        x: offset,
        scale: 0.985,
        filter: "blur(12px)"
      },
      {
        opacity: 1,
        x: 0,
        scale: 1,
        filter: "blur(0px)",
        duration: 0.62,
        ease: "power3.out",
        overwrite: "auto"
      }
    );
  }, [direction, enabled, ref, trigger]);
}
