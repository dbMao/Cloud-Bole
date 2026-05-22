import type { HTMLAttributes } from "react";
import { cn } from "@/lib/cn";

export default function FloatingCard({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("floating-card", className)} {...props} />;
}
