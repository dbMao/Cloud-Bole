import Link from "next/link";
import type { ReactNode } from "react";
import { cn } from "@/lib/cn";

type GlowButtonProps = {
  href: string;
  variant?: "primary" | "secondary";
  className?: string;
  children: ReactNode;
};

export default function GlowButton({
  href,
  variant = "primary",
  className,
  children
}: GlowButtonProps) {
  return (
    <Link href={href} className={cn("cta-button", `cta-button-${variant}`, className)}>
      {children}
    </Link>
  );
}
