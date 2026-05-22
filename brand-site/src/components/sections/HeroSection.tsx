"use client";

import { ArrowDown, BrainCircuit, Search, Sparkles, Workflow } from "lucide-react";
import { useLayoutEffect, useRef } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import Navbar from "@/components/layout/Navbar";
import GlowButton from "@/components/ui/GlowButton";
import { heroContent } from "@/content/home";
import useParallaxLayers from "@/hooks/useParallaxLayers";

gsap.registerPlugin(ScrollTrigger);

const abilityIcons = [Sparkles, Search, Workflow, BrainCircuit];

export default function HeroSection() {
  const sectionRef = useRef<HTMLElement | null>(null);
  const boardRef = useRef<HTMLDivElement | null>(null);

  useParallaxLayers(boardRef, true);

  useLayoutEffect(() => {
    if (!sectionRef.current || !boardRef.current) return;

    const board = boardRef.current;
    const ctx = gsap.context(() => {
      gsap.fromTo(
        board.querySelectorAll(".hero-reveal"),
        { y: 26, opacity: 0, filter: "blur(8px)" },
        {
          y: 0,
          opacity: 1,
          filter: "blur(0px)",
          stagger: 0.08,
          duration: 1,
          ease: "power3.out"
        }
      );

      gsap
        .timeline({
          scrollTrigger: {
            trigger: sectionRef.current,
            start: "top top",
            end: "bottom top",
            scrub: 0.62
          }
        })
        .to(
          ".hero-capability-resume",
          {
            y: -34,
            x: 52,
            scale: 1.22,
            opacity: 0.96,
            boxShadow: "0 24px 64px rgba(72, 108, 220, 0.26)",
            ease: "none"
          },
          0.56
        )
        .to(
          ".hero-board-module-resume",
          {
            x: 180,
            y: -230,
            scale: 2.08,
            zIndex: 22,
            boxShadow: "0 34px 82px rgba(36, 42, 67, 0.24)",
            ease: "none"
          },
          0.58
        )
        .to(
          ".hero-board-module-search",
          {
            x: 130,
            y: -84,
            scale: 1.42,
            opacity: 0.72,
            ease: "none"
          },
          0.58
        )
        .to(
          ".hero-board-module-hall, .hero-board-module-review",
          {
            opacity: 0,
            y: 48,
            filter: "blur(11px)",
            ease: "none"
          },
          0.6
        )
        .to(
          ".hero-center, .hero-bottom-rail, .hero-board-trail, .hero-board-glow, .hero-atmos-grid, .hero-collab-map",
          {
            opacity: 0.08,
            filter: "blur(12px)",
            ease: "none"
          },
          0.72
        )
        .to(
          board,
          {
            scale: 0.94,
            y: -36,
            opacity: 0.8,
            filter: "blur(5px)",
            ease: "none"
          },
          0.74
        );
    }, sectionRef);

    return () => ctx.revert();
  }, []);

  return (
    <section ref={sectionRef} className="hero-section" id="top">
      <div className="landing-shell hero-stage">
        <div ref={boardRef} className="hero-board">
          <Navbar />

          <div className="hero-board-glow hero-board-glow-left" />
          <div className="hero-board-glow hero-board-glow-right" />
          <div className="hero-board-glow hero-board-glow-center" />
          <div className="hero-board-trail" />
          <div className="hero-atmos-grid" />

          <div className="hero-center">
            <span className="hero-kicker hero-reveal">
              <Sparkles size={14} />
              AI 求职训练系统
            </span>
            <h1 className="hero-brand-title hero-reveal">{heroContent.brand}</h1>
            <p className="hero-brand-slogan hero-reveal">{heroContent.slogan}</p>
            <p className="hero-brand-subtitle hero-reveal">{heroContent.subtitle}</p>

            <div className="hero-actions hero-reveal">
              <GlowButton href={heroContent.primary.href}>{heroContent.primary.label}</GlowButton>
              <GlowButton href={heroContent.secondary.href} variant="secondary">
                {heroContent.secondary.label}
              </GlowButton>
            </div>

            <div className="hero-collab-map hero-reveal" aria-hidden="true">
              <span className="hero-collab-node hero-collab-center">Cloud Bole OS</span>
              <span className="hero-collab-node hero-collab-resume">Resume Agent</span>
              <span className="hero-collab-node hero-collab-search">Search & Learn</span>
              <span className="hero-collab-node hero-collab-hall">Interview Hall</span>
              <span className="hero-collab-node hero-collab-review">Review Report</span>
            </div>
          </div>

          <div className="hero-board-module hero-board-module-resume hero-reveal" data-parallax="-0.14">
            <small>{heroContent.modules[0].label}</small>
            <strong>{heroContent.modules[0].title}</strong>
            <p>{heroContent.modules[0].detail}</p>
          </div>

          <div className="hero-board-module hero-board-module-search hero-reveal" data-parallax="0.09">
            <small>{heroContent.modules[1].label}</small>
            <strong>{heroContent.modules[1].title}</strong>
            <p>{heroContent.modules[1].detail}</p>
          </div>

          <div className="hero-board-module hero-board-module-hall hero-reveal" data-parallax="0.14">
            <small>{heroContent.modules[2].label}</small>
            <strong>{heroContent.modules[2].title}</strong>
            <p>{heroContent.modules[2].detail}</p>
          </div>

          <div className="hero-board-module hero-board-module-review hero-reveal" data-parallax="-0.08">
            <small>{heroContent.modules[3].label}</small>
            <strong>{heroContent.modules[3].title}</strong>
            <p>{heroContent.modules[3].detail}</p>
          </div>

          <div className="hero-bottom-rail hero-reveal">
            {heroContent.abilities.map((item, index) => {
              const Icon = abilityIcons[index] ?? Sparkles;
              const capabilityClass = index === 0 ? "hero-capability hero-capability-resume" : "hero-capability";
              return (
                <div key={item} className={capabilityClass}>
                  <Icon size={16} />
                  <span>{item}</span>
                </div>
              );
            })}
            <button type="button" className="hero-scroll-cue" aria-label="进入下一场景">
              <ArrowDown size={16} />
            </button>
          </div>
        </div>
      </div>
    </section>
  );
}
