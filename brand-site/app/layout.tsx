import type { Metadata } from "next";
import type { ReactNode } from "react";
import { Poppins } from "next/font/google";
import "./globals.css";

const poppins = Poppins({
  subsets: ["latin"],
  variable: "--font-poppins",
  display: "swap",
  weight: ["400", "500", "600", "700"]
});

export const metadata: Metadata = {
  title: "云端伯乐 | Cloud Bole",
  description: "从智能简历、搜索学习、模拟面试到赛后复盘，构建一条持续进化的 AI 求职训练路径。"
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="zh-CN">
      <body className={poppins.variable}>{children}</body>
    </html>
  );
}
