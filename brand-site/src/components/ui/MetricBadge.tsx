import type { ReactNode } from "react";
import { cn } from "@/lib/cn";

export default function MetricBadge({
  children,
  className
}: {
  children: ReactNode;
  className?: string;
}) {
  return <span className={cn("metric-badge", className)}>{children}</span>;
}
