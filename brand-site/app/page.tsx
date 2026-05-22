import CTASection from "@/components/sections/CTASection";
import HeroSection from "@/components/sections/HeroSection";
import InterviewHallSection from "@/components/sections/InterviewHallSection";
import KnowledgeEngineSection from "@/components/sections/KnowledgeEngineSection";
import ResumeAgentSection from "@/components/sections/ResumeAgentSection";
import ReviewReportSection from "@/components/sections/ReviewReportSection";
import SearchLearnAgentSection from "@/components/sections/SearchLearnAgentSection";
import SmoothScroll from "@/components/ui/SmoothScroll";

export default function Home() {
  return (
    <SmoothScroll>
      <main className="landing-page">
        <HeroSection />
        <ResumeAgentSection />
        <SearchLearnAgentSection />
        <InterviewHallSection />
        <ReviewReportSection />
        <KnowledgeEngineSection />
        <CTASection />
      </main>
    </SmoothScroll>
  );
}
