import { cn } from "@/lib/cn";

export default function GradientBackdrop({
  className,
  variant = "cool"
}: {
  className?: string;
  variant?: "cool" | "warm" | "mixed";
}) {
  return <div aria-hidden="true" className={cn("gradient-backdrop", `gradient-backdrop-${variant}`, className)} />;
}
