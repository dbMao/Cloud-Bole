import { cn } from "@/lib/cn";

export default function WarmCoolGlow({
  className,
  warm = false
}: {
  className?: string;
  warm?: boolean;
}) {
  return <div aria-hidden="true" className={cn("warm-cool-glow", warm ? "warm" : "cool", className)} />;
}
