import type { HTMLAttributes } from "react";
import { cn } from "@/lib/cn";

export default function MiniCard({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("mini-card", className)} {...props} />;
}
