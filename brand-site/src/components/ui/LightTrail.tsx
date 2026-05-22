import { cn } from "@/lib/cn";

export default function LightTrail({
  className,
  direction = "horizontal"
}: {
  className?: string;
  direction?: "horizontal" | "vertical" | "loop";
}) {
  return <div aria-hidden="true" className={cn("light-trail", `light-trail-${direction}`, className)} />;
}
