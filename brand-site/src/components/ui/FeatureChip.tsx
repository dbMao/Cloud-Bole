import type { ReactNode } from "react";
import { cn } from "@/lib/cn";

export default function FeatureChip({
  children,
  className
}: {
  children: ReactNode;
  className?: string;
}) {
  return <span className={cn("feature-chip", className)}>{children}</span>;
}
