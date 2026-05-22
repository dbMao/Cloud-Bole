"use client";

import { PlayCircle, Search, Sparkles } from "lucide-react";
import { useRef } from "react";
import SectionEyebrow from "@/components/ui/SectionEyebrow";
import { searchLearnContent } from "@/content/home";
import useSceneReveal from "@/hooks/useSceneReveal";
import useSceneTakeover from "@/hooks/useSceneTakeover";

export default function SearchLearnAgentSection() {
  const sectionRef = useRef<HTMLElement | null>(null);
  const copyRef = useRef<HTMLDivElement | null>(null);
  const visualRef = useRef<HTMLDivElement | null>(null);

  useSceneReveal(sectionRef, copyRef, visualRef, true, {
    copyFromX: 38,
    visualFromX: 128,
    blurFrom: 12
  });

  useSceneTakeover(sectionRef, copyRef, visualRef, true, {
    start: "top top",
    end: "bottom top",
    copyX: -132,
    visualX: 182,
    visualScale: 0.942,
    blurTo: 9,
    hold: 0.72
  });

  return (
    <section ref={sectionRef} className="scene-page search-scene" id="search-learn-agent">
      <div className="landing-shell scene-page-shell">
        <div className="scene-board">
          <div ref={copyRef} className="scene-copy">
            <SectionEyebrow>{searchLearnContent.eyebrow}</SectionEyebrow>
            <h2 className="scene-title">{searchLearnContent.title}</h2>
            <p className="scene-description">{searchLearnContent.description}</p>
            <ul className="scene-bullets">
              {searchLearnContent.bullets.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>

          <div ref={visualRef} className="scene-visual">
            <div className="scene-takeover-link" aria-hidden="true" />
            <div className="scene-panel search-panel">
              <div className="search-panel-bar">
                <Search size={16} />
                <span>{searchLearnContent.panel.query}</span>
              </div>

              <div className="search-refinement-row">
                {searchLearnContent.panel.refinements.map((item) => (
                  <span key={item}>{item}</span>
                ))}
              </div>

              <div className="search-results-grid">
                {searchLearnContent.panel.results.map((item) => (
                  <article key={item.title} className="search-result-card">
                    <small>{item.type}</small>
                    <strong>{item.title}</strong>
                    <p>{item.note}</p>
                    <span className="search-result-link">
                      {item.type === "视频" ? <PlayCircle size={14} /> : <Sparkles size={14} />}
                      已加入学习路径
                    </span>
                  </article>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
