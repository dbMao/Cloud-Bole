import type { ReactNode } from "react";
import { cn } from "@/lib/cn";

type SectionTitleProps = {
  title: ReactNode;
  description?: ReactNode;
  className?: string;
};

export default function SectionTitle({ title, description, className }: SectionTitleProps) {
  return (
    <div className={cn("section-title-block", className)}>
      <h2>{title}</h2>
      {description ? <p className="section-body">{description}</p> : null}
    </div>
  );
}
