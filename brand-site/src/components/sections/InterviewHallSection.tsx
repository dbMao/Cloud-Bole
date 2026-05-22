"use client";

import { BrainCircuit, MicVocal, Radar, Sparkles } from "lucide-react";
import { useRef } from "react";
import SectionEyebrow from "@/components/ui/SectionEyebrow";
import { hallContent } from "@/content/home";
import useSceneReveal from "@/hooks/useSceneReveal";
import useSceneTakeover from "@/hooks/useSceneTakeover";

const icons = [Radar, MicVocal, Sparkles, BrainCircuit];

export default function InterviewHallSection() {
  const sectionRef = useRef<HTMLElement | null>(null);
  const copyRef = useRef<HTMLDivElement | null>(null);
  const visualRef = useRef<HTMLDivElement | null>(null);

  useSceneReveal(sectionRef, copyRef, visualRef, true, {
    copyFromX: 46,
    visualFromX: 144,
    blurFrom: 14
  });

  useSceneTakeover(sectionRef, copyRef, visualRef, true, {
    start: "top top",
    end: "bottom top",
    copyX: -104,
    visualX: 174,
    visualScale: 0.946,
    blurTo: 9,
    hold: 0.7
  });

  return (
    <section ref={sectionRef} className="scene-page hall-scene" id="interview-hall">
      <div className="landing-shell scene-page-shell">
        <div className="scene-board hall-board">
          <div ref={copyRef} className="scene-copy">
            <SectionEyebrow>{hallContent.eyebrow}</SectionEyebrow>
            <h2 className="scene-title">{hallContent.title}</h2>
            <p className="scene-description">{hallContent.description}</p>

            <div className="hall-highlight-list">
              {hallContent.highlights.map((item, index) => {
                const Icon = icons[index];
                return (
                  <span key={item}>
                    <Icon size={15} />
                    {item}
                  </span>
                );
              })}
            </div>
          </div>

          <div ref={visualRef} className="scene-visual">
            <div className="scene-takeover-link" aria-hidden="true" />
            <div className="scene-panel hall-panel">
              <div className="hall-panel-topbar">
                <span>INTERVIEW HALL</span>
                <span>ROUND 03 · LIVE</span>
              </div>

              <div className="hall-transcript-stack">
                <article className="hall-transcript-card hall-transcript-question">
                  <small>当前问题</small>
                  <p>{hallContent.panel.currentQuestion}</p>
                </article>

                <article className="hall-transcript-card hall-transcript-answer">
                  <small>候选人回答</small>
                  <p>{hallContent.panel.candidateAnswer}</p>
                </article>

                <article className="hall-transcript-card hall-transcript-followup">
                  <small>AI 追问</small>
                  <p>{hallContent.panel.followup}</p>
                </article>
              </div>

              <div className="hall-analysis-row">
                <div className="hall-analysis-focus">
                  <small>Agent 决策焦点</small>
                  <strong>{hallContent.panel.insight}</strong>
                </div>

                <div className="hall-metric-grid">
                  {hallContent.panel.metrics.map((metric) => (
                    <article key={metric.label}>
                      <strong>{metric.value}</strong>
                      <span>{metric.label}</span>
                    </article>
                  ))}
                </div>
              </div>

              <div className="hall-footer-row">
                {hallContent.panel.footer.map((item) => (
                  <span key={item}>{item}</span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
