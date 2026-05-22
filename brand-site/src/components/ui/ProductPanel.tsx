import { forwardRef, type HTMLAttributes } from "react";
import { cn } from "@/lib/cn";

const ProductPanel = forwardRef<HTMLDivElement, HTMLAttributes<HTMLDivElement>>(function ProductPanel(
  { className, ...props },
  ref
) {
  return <div ref={ref} className={cn("product-panel", className)} {...props} />;
});

export default ProductPanel;
