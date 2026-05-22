import { forwardRef, type HTMLAttributes } from "react";
import { cn } from "@/lib/cn";

const FloatingPanel = forwardRef<HTMLDivElement, HTMLAttributes<HTMLDivElement>>(function FloatingPanel(
  { className, ...props },
  ref
) {
  return <div ref={ref} className={cn("floating-panel", className)} {...props} />;
});

export default FloatingPanel;
