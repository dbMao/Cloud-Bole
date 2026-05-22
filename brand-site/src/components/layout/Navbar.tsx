"use client";

import { ArrowUpRight, Sparkles } from "lucide-react";
import GlowButton from "@/components/ui/GlowButton";
import { heroContent, siteNav } from "@/content/home";

export default function Navbar() {
  return (
    <header className="hero-navbar">
      <a href="#top" className="hero-navbar-brand" aria-label="云端伯乐首页">
        <span className="hero-navbar-brand-mark">
          <Sparkles size={14} />
        </span>
        <span className="hero-navbar-brand-copy">
          <strong>{heroContent.brand}</strong>
          <em>{heroContent.brandEnglish}</em>
        </span>
      </a>

      <nav className="hero-navbar-nav" aria-label="品牌导航">
        {siteNav.map((item) => (
          <a key={item.href} href={item.href}>
            {item.label}
          </a>
        ))}
      </nav>

      <GlowButton href={heroContent.primary.href} variant="secondary" className="hero-navbar-cta">
        进入工作台
        <ArrowUpRight size={15} />
      </GlowButton>
    </header>
  );
}
