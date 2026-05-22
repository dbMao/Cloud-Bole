import { cn } from "@/lib/cn";

export default function WarmCoolOrb({
  className,
  tone = "cool"
}: {
  className?: string;
  tone?: "cool" | "warm" | "violet";
}) {
  return <div aria-hidden="true" className={cn("warm-cool-orb", `warm-cool-orb-${tone}`, className)} />;
}
