export const designTokens = {
  colors: {
    bgBase: "#F7F9FC",
    bgSoft: "#F2F6FD",
    bgWhite: "#FCFCFE",
    title: "#162032",
    body: "#5E6B82",
    muted: "#8A94A8",
    blue: "#4B74FF",
    blueHover: "#365CE5",
    cool: "#DCE8FF",
    coolStrong: "#C7DAFF",
    warm: "#FFE7D6",
    warmStrong: "#FFD8C2",
    violet: "#ECE8FF",
    line: "rgba(115, 130, 170, 0.14)"
  },
  radius: {
    heroCard: 32,
    panel: 24,
    miniCard: 18,
    pill: 999
  },
  spacing: {
    shell: 1280,
    sectionY: 120,
    heroTop: 140
  },
  shadow: {
    panel: "0 24px 80px rgba(28, 58, 120, 0.10)",
    card: "0 14px 40px rgba(28, 58, 120, 0.08)",
    soft: "0 10px 30px rgba(28, 58, 120, 0.07)"
  },
  motion: {
    textIn: 0.8,
    cardIn: 1,
    float: 5
  }
} as const;

export type DesignTokens = typeof designTokens;
