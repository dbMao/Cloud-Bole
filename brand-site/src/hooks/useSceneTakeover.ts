"use client";

import { useEffect, type RefObject } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);

type SceneTakeoverOptions = {
  start?: string;
  end?: string;
  hold?: number;
  copyFade?: number;
  visualScale?: number;
  blurTo?: number;
  copyX?: number;
  visualX?: number;
  copyY?: number;
  visualY?: number;
  visualOpacity?: number;
};

export default function useSceneTakeover(
  sectionRef: RefObject<HTMLElement | null>,
  copyRef: RefObject<HTMLElement | null>,
  visualRef: RefObject<HTMLElement | null>,
  enabled: boolean,
  options?: SceneTakeoverOptions
) {
  useEffect(() => {
    if (!enabled || !sectionRef.current || !copyRef.current || !visualRef.current) {
      return;
    }

    const hold = options?.hold ?? 0.72;
    const blurPeak = options?.blurTo ?? 8;
    const handoffStart = Math.min(hold + 0.08, 0.88);
    const blurWindow = 0.09;
    const blurPeakPoint = Math.min(handoffStart + blurWindow, 0.95);

    const ctx = gsap.context(() => {
      gsap
        .timeline({
          scrollTrigger: {
            trigger: sectionRef.current,
            start: options?.start ?? "top top",
            end: options?.end ?? "bottom top",
            scrub: 0.66
          }
        })
        .to({}, { duration: hold })
        .to(
          copyRef.current,
          {
            duration: handoffStart - hold,
            x: (options?.copyX ?? -96) * 0.35,
            y: options?.copyY ?? 0,
            opacity: 1,
            filter: "blur(0px)",
            ease: "none"
          },
          hold
        )
        .to(
          visualRef.current,
          {
            duration: handoffStart - hold,
            x: (options?.visualX ?? 144) * 0.34,
            y: (options?.visualY ?? -12) * 0.34,
            scale: 1,
            opacity: 1,
            filter: "blur(0px)",
            ease: "none"
          },
          hold
        )
        .to(
          copyRef.current,
          {
            duration: blurPeakPoint - handoffStart,
            x: (options?.copyX ?? -96) * 0.8,
            opacity: Math.max((options?.copyFade ?? 0.86) + 0.04, 0.78),
            filter: `blur(${Math.max(blurPeak - 3, 2)}px)`,
            ease: "none"
          },
          handoffStart
        )
        .to(
          visualRef.current,
          {
            duration: blurPeakPoint - handoffStart,
            x: (options?.visualX ?? 144) * 0.82,
            y: (options?.visualY ?? -12) * 0.84,
            scale: (options?.visualScale ?? 0.95) + 0.018,
            opacity: (options?.visualOpacity ?? 0.92) + 0.04,
            filter: `blur(${blurPeak}px)`,
            ease: "none"
          },
          handoffStart
        )
        .to(
          copyRef.current,
          {
            duration: 1 - blurPeakPoint,
            x: options?.copyX ?? -96,
            y: options?.copyY ?? 0,
            opacity: options?.copyFade ?? 0.86,
            filter: "blur(0px)",
            ease: "none"
          },
          blurPeakPoint
        )
        .to(
          visualRef.current,
          {
            duration: 1 - blurPeakPoint,
            x: options?.visualX ?? 144,
            y: options?.visualY ?? -12,
            scale: options?.visualScale ?? 0.95,
            opacity: options?.visualOpacity ?? 0.92,
            filter: "blur(0px)",
            ease: "none"
          },
          blurPeakPoint
        );
    }, sectionRef);

    return () => ctx.revert();
  }, [
    copyRef,
    enabled,
    options?.hold,
    options?.blurTo,
    options?.copyFade,
    options?.copyX,
    options?.copyY,
    options?.end,
    options?.start,
    options?.visualOpacity,
    options?.visualScale,
    options?.visualX,
    options?.visualY,
    sectionRef,
    visualRef
  ]);
}
