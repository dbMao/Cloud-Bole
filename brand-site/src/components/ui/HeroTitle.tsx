import { cn } from "@/lib/cn";

export default function HeroTitle({
  lines,
  className
}: {
  lines: string[];
  className?: string;
}) {
  return (
    <div className={cn("hero-brand-lockup", className)}>
      {lines.map((line) => (
        <span key={line} className="hero-brand-line">
          {line}
        </span>
      ))}
    </div>
  );
}
