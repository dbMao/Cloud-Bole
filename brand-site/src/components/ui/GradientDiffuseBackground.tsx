import { cn } from "@/lib/cn";

export default function GradientDiffuseBackground({
  className,
  variant = "hero"
}: {
  className?: string;
  variant?: "hero" | "innovation" | "hall" | "loop" | "knowledge" | "cta";
}) {
  return <div aria-hidden="true" className={cn("gradient-diffuse-background", `gradient-diffuse-${variant}`, className)} />;
}
