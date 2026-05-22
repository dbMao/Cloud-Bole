import type { HTMLAttributes } from "react";
import { cn } from "@/lib/cn";

export default function ProductCard({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("product-card", className)} {...props} />;
}
