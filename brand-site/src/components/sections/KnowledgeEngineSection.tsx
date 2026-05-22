"use client";

import { Network, Sparkles } from "lucide-react";
import { useRef } from "react";
import SectionEyebrow from "@/components/ui/SectionEyebrow";
import { knowledgeContent } from "@/content/home";
import useSceneReveal from "@/hooks/useSceneReveal";
import useSceneTakeover from "@/hooks/useSceneTakeover";

export default function KnowledgeEngineSection() {
  const sectionRef = useRef<HTMLElement | null>(null);
  const copyRef = useRef<HTMLDivElement | null>(null);
  const visualRef = useRef<HTMLDivElement | null>(null);

  useSceneReveal(sectionRef, copyRef, visualRef, true, {
    copyFromX: 42,
    visualFromX: 110,
    blurFrom: 12
  });

  useSceneTakeover(sectionRef, copyRef, visualRef, true, {
    start: "top top",
    end: "bottom top",
    copyX: -54,
    visualX: 96,
    visualScale: 0.968,
    blurTo: 5,
    hold: 0.8
  });

  return (
    <section ref={sectionRef} className="scene-page knowledge-scene" id="knowledge-engine">
      <div className="landing-shell scene-page-shell">
        <div className="scene-board">
          <div ref={copyRef} className="scene-copy">
            <SectionEyebrow>{knowledgeContent.eyebrow}</SectionEyebrow>
            <h2 className="scene-title">{knowledgeContent.title}</h2>
            <p className="scene-description">{knowledgeContent.description}</p>
            <ul className="scene-bullets">
              {knowledgeContent.bullets.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>

          <div ref={visualRef} className="scene-visual">
            <div className="scene-takeover-link" aria-hidden="true" />
            <div className="scene-panel knowledge-panel">
              <div className="knowledge-core">
                <span>
                  <Network size={16} />
                  Graph + RAG
                </span>
                <strong>岗位、问题、知识点与学习资料的统一连接层</strong>
                <p>让复盘结果、岗位目标与题库不再分散，而是进入同一个知识引擎里协同工作。</p>
              </div>

              <div className="knowledge-pillar-grid">
                {knowledgeContent.pillars.map((pillar) => (
                  <article key={pillar.title}>
                    <small>{pillar.title}</small>
                    <p>{pillar.detail}</p>
                  </article>
                ))}
              </div>

              <div className="knowledge-node-cloud">
                {knowledgeContent.nodes.map((node) => (
                  <span key={node}>
                    <Sparkles size={12} />
                    {node}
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
