import type { ReactNode } from "react";
import { cn } from "@/lib/cn";

export default function SectionEyebrow({
  children,
  className
}: {
  children: ReactNode;
  className?: string;
}) {
  return <span className={cn("section-eyebrow", className)}>{children}</span>;
}
