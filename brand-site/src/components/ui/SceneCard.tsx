import { forwardRef, type HTMLAttributes } from "react";
import { cn } from "@/lib/cn";

const SceneCard = forwardRef<HTMLDivElement, HTMLAttributes<HTMLDivElement>>(function SceneCard(
  { className, ...props },
  ref
) {
  return <div ref={ref} className={cn("scene-card", className)} {...props} />;
});

export default SceneCard;
