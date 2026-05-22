"use client";

import { ArrowUpRight } from "lucide-react";
import { useRef } from "react";
import GlowButton from "@/components/ui/GlowButton";
import SectionEyebrow from "@/components/ui/SectionEyebrow";
import { ctaContent } from "@/content/home";
import useSceneReveal from "@/hooks/useSceneReveal";

export default function CTASection() {
  const sectionRef = useRef<HTMLElement | null>(null);
  const copyRef = useRef<HTMLDivElement | null>(null);
  const visualRef = useRef<HTMLDivElement | null>(null);

  useSceneReveal(sectionRef, copyRef, visualRef, true, {
    copyFromX: 24,
    visualFromX: 72,
    blurFrom: 10
  });

  return (
    <section ref={sectionRef} className="cta-section" id="cta">
      <div className="landing-shell cta-shell">
        <div className="cta-board">
          <div ref={copyRef} className="cta-copy">
            <SectionEyebrow>{ctaContent.eyebrow}</SectionEyebrow>
            <h2 className="cta-title">{ctaContent.title}</h2>
            <p className="cta-description">{ctaContent.description}</p>
          </div>

          <div ref={visualRef} className="cta-actions">
            <GlowButton href={ctaContent.primary.href}>{ctaContent.primary.label}</GlowButton>
            <GlowButton href={ctaContent.secondary.href} variant="secondary">
              {ctaContent.secondary.label}
              <ArrowUpRight size={15} />
            </GlowButton>
          </div>
        </div>
      </div>
    </section>
  );
}
