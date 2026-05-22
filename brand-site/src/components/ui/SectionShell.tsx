import type { ReactNode } from "react";
import { cn } from "@/lib/cn";

export function SectionShell({
  id,
  kicker,
  title,
  copy,
  className,
  children
}: {
  id?: string;
  kicker: string;
  title: string;
  copy: string;
  className?: string;
  children: ReactNode;
}) {
  return (
    <section id={id} className={cn("section-shell", className)}>
      <div className="section-heading">
        <span className="section-kicker">{kicker}</span>
        <h2>{title}</h2>
        <p>{copy}</p>
      </div>
      {children}
    </section>
  );
}
