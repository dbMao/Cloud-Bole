"use client";

import { ArrowUpRight, BadgeCheck } from "lucide-react";
import { useRef } from "react";
import SectionEyebrow from "@/components/ui/SectionEyebrow";
import { reviewContent } from "@/content/home";
import useSceneReveal from "@/hooks/useSceneReveal";
import useSceneTakeover from "@/hooks/useSceneTakeover";

export default function ReviewReportSection() {
  const sectionRef = useRef<HTMLElement | null>(null);
  const copyRef = useRef<HTMLDivElement | null>(null);
  const visualRef = useRef<HTMLDivElement | null>(null);

  useSceneReveal(sectionRef, copyRef, visualRef, true, {
    copyFromX: 40,
    visualFromX: 118,
    blurFrom: 12
  });

  useSceneTakeover(sectionRef, copyRef, visualRef, true, {
    start: "top top",
    end: "bottom top",
    copyX: -92,
    visualX: 148,
    visualY: -24,
    visualScale: 0.944,
    blurTo: 8,
    hold: 0.72
  });

  return (
    <section ref={sectionRef} className="scene-page review-scene" id="review-report">
      <div className="landing-shell scene-page-shell">
        <div className="scene-board">
          <div ref={copyRef} className="scene-copy">
            <SectionEyebrow>{reviewContent.eyebrow}</SectionEyebrow>
            <h2 className="scene-title">{reviewContent.title}</h2>
            <p className="scene-description">{reviewContent.description}</p>
            <ul className="scene-bullets">
              {reviewContent.bullets.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>

          <div ref={visualRef} className="scene-visual">
            <div className="scene-takeover-link" aria-hidden="true" />
            <div className="scene-panel review-panel">
              <div className="review-summary-card">
                <small>本轮总结</small>
                <p>{reviewContent.panel.summary}</p>
              </div>

              <div className="review-score-grid">
                {reviewContent.panel.scores.map((item) => (
                  <article key={item.label} className={`review-score-card review-score-card-${item.tone}`}>
                    <span>{item.label}</span>
                    <strong>{item.value}</strong>
                  </article>
                ))}
              </div>

              <div className="review-advice-columns">
                <div>
                  <small>下一轮建议</small>
                  <ul>
                    {reviewContent.panel.suggestions.map((item) => (
                      <li key={item}>
                        <BadgeCheck size={15} />
                        {item}
                      </li>
                    ))}
                  </ul>
                </div>

                <div>
                  <small>推荐资料</small>
                  <ul className="review-resource-list">
                    {reviewContent.panel.resources.map((item) => (
                      <li key={item}>
                        {item}
                        <ArrowUpRight size={14} />
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
