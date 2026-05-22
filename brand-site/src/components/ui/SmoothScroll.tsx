"use client";

import { PropsWithChildren } from "react";
import useLenisScroll from "@/hooks/useLenisScroll";

export default function SmoothScroll({ children }: PropsWithChildren) {
  useLenisScroll();

  return <>{children}</>;
}
