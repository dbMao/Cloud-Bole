import type { ReactNode } from "react";
import { cn } from "@/lib/cn";

export default function SoftBadge({
  children,
  className
}: {
  children: ReactNode;
  className?: string;
}) {
  return <span className={cn("soft-badge", className)}>{children}</span>;
}
