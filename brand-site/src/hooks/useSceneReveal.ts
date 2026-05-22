"use client";

import { useEffect, type RefObject } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);

type SceneRevealOptions = {
  start?: string;
  end?: string;
  copyFromX?: number;
  visualFromX?: number;
  copyY?: number;
  visualY?: number;
  blurFrom?: number;
};

export default function useSceneReveal(
  sectionRef: RefObject<HTMLElement | null>,
  copyRef: RefObject<HTMLElement | null>,
  visualRef: RefObject<HTMLElement | null>,
  enabled: boolean,
  options?: SceneRevealOptions
) {
  useEffect(() => {
    if (!enabled || !sectionRef.current || !copyRef.current || !visualRef.current) {
      return;
    }

    const ctx = gsap.context(() => {
      gsap.fromTo(
        copyRef.current,
        {
          x: options?.copyFromX ?? 54,
          y: options?.copyY ?? 18,
          opacity: 0,
          rotateX: -6,
          filter: `blur(${options?.blurFrom ?? 10}px)`
        },
        {
          x: 0,
          y: 0,
          opacity: 1,
          rotateX: 0,
          filter: "blur(0px)",
          ease: "power3.out",
          scrollTrigger: {
            trigger: sectionRef.current,
            start: options?.start ?? "top 88%",
            end: options?.end ?? "top 36%",
            scrub: 0.7
          }
        }
      );

      gsap.fromTo(
        visualRef.current,
        {
          x: options?.visualFromX ?? 96,
          y: options?.visualY ?? 20,
          opacity: 0,
          scale: 0.92,
          rotateY: 6,
          filter: `blur(${options?.blurFrom ?? 14}px)`
        },
        {
          x: 0,
          y: 0,
          opacity: 1,
          scale: 1,
          rotateY: 0,
          filter: "blur(0px)",
          ease: "power3.out",
          scrollTrigger: {
            trigger: sectionRef.current,
            start: options?.start ?? "top 90%",
            end: options?.end ?? "top 34%",
            scrub: 0.74
          }
        }
      );
    }, sectionRef);

    return () => ctx.revert();
  }, [
    copyRef,
    enabled,
    options?.blurFrom,
    options?.copyFromX,
    options?.copyY,
    options?.end,
    options?.start,
    options?.visualFromX,
    options?.visualY,
    sectionRef,
    visualRef
  ]);
}
