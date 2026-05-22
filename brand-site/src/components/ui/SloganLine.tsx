import { cn } from "@/lib/cn";

export default function SloganLine({
  children,
  className
}: {
  children: string;
  className?: string;
}) {
  return <p className={cn("slogan-line", className)}>{children}</p>;
}
