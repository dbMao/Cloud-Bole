"use client";

import { FileText, MessageSquareQuote, TriangleAlert } from "lucide-react";
import { useRef } from "react";
import SectionEyebrow from "@/components/ui/SectionEyebrow";
import { resumeContent } from "@/content/home";
import useSceneReveal from "@/hooks/useSceneReveal";
import useSceneTakeover from "@/hooks/useSceneTakeover";

export default function ResumeAgentSection() {
  const sectionRef = useRef<HTMLElement | null>(null);
  const copyRef = useRef<HTMLDivElement | null>(null);
  const visualRef = useRef<HTMLDivElement | null>(null);

  useSceneReveal(sectionRef, copyRef, visualRef, true, {
    copyFromX: 42,
    visualFromX: 112,
    blurFrom: 12
  });

  useSceneTakeover(sectionRef, copyRef, visualRef, true, {
    start: "top top",
    end: "bottom top",
    copyX: -112,
    visualX: 168,
    visualScale: 0.948,
    blurTo: 8,
    hold: 0.72
  });

  return (
    <section ref={sectionRef} className="scene-page resume-scene" id="resume-agent">
      <div className="landing-shell scene-page-shell">
        <div className="scene-board">
          <div ref={copyRef} className="scene-copy">
            <SectionEyebrow>{resumeContent.eyebrow}</SectionEyebrow>
            <h2 className="scene-title">{resumeContent.title}</h2>
            <p className="scene-description">{resumeContent.description}</p>
            <ul className="scene-bullets">
              {resumeContent.bullets.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>

          <div ref={visualRef} className="scene-visual">
            <div className="scene-takeover-link" aria-hidden="true" />
            <div className="scene-panel resume-panel">
              <div className="resume-panel-top">
                <span>
                  <MessageSquareQuote size={15} />
                  对话梳理
                </span>
                <span>
                  <FileText size={15} />
                  STAR 输出
                </span>
              </div>

              <div className="resume-panel-columns">
                <article className="resume-draft-card">
                  <small>候选人原始表达</small>
                  <p>{resumeContent.panel.prompt}</p>
                  <div className="resume-draft-quote">{resumeContent.panel.draft}</div>
                </article>

                <article className="resume-star-card">
                  {resumeContent.panel.star.map((item) => (
                    <div key={item.label} className="resume-star-row">
                      <span>{item.label}</span>
                      <p>{item.content}</p>
                    </div>
                  ))}
                </article>
              </div>

              <div className="resume-tips-row">
                {resumeContent.panel.tips.map((item) => (
                  <span key={item}>
                    <TriangleAlert size={14} />
                    {item}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
