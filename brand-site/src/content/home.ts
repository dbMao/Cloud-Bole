const legacyBase = (process.env.NEXT_PUBLIC_LEGACY_APP_URL || "http://localhost:5173").replace(/\/$/, "");

export type NavItem = {
  label: string;
  href: string;
};

export type CtaLink = {
  label: string;
  href: string;
  variant: "primary" | "secondary";
};

export type HeroModule = {
  label: string;
  title: string;
  detail: string;
  tone: "resume" | "search" | "hall" | "review";
};

export type SceneContent = {
  eyebrow: string;
  title: string;
  description: string;
  bullets: string[];
};

export const legacyLinks = {
  dashboard: `${legacyBase}/dashboard/index`,
  resume: `${legacyBase}/dashboard/resume`,
  aiSearch: `${legacyBase}/dashboard/ai-search`,
  interviewPrep: `${legacyBase}/interview-prep`,
  interviewRoom: `${legacyBase}/interview-room`,
  report: `${legacyBase}/report`
};

export const siteNav: NavItem[] = [
  { label: "产品场景", href: "#resume-agent" },
  { label: "训练流程", href: "#interview-hall" },
  { label: "复盘体系", href: "#review-report" },
  { label: "知识引擎", href: "#knowledge-engine" }
];

export const heroContent = {
  brand: "云端伯乐",
  brandEnglish: "CLOUD BOLE",
  slogan: "慧眼识骥，云见千里",
  subtitle: "多 Agent 协作，把简历、学习、模拟与复盘组织成一条持续进化的求职训练链。",
  primary: {
    label: "立即体验",
    href: legacyLinks.dashboard,
    variant: "primary" as const
  },
  secondary: {
    label: "查看演示",
    href: "#resume-agent",
    variant: "secondary" as const
  },
  abilities: ["智能简历 Agent", "搜索学习 Agent", "智能面试大厅", "赛后复盘"],
  modules: [
    {
      label: "Resume Agent",
      title: "对话生成 / STAR 重构",
      detail: "把经历整理成可表达的面试资产。",
      tone: "resume"
    },
    {
      label: "Search & Learn",
      title: "视频文档 / 定向学习",
      detail: "围绕岗位与短板组织准备路径。",
      tone: "search"
    },
    {
      label: "Interview Hall",
      title: "多模态 / 全双工 / 决策链",
      detail: "在真实压力链路中动态训练。",
      tone: "hall"
    },
    {
      label: "Review Report",
      title: "评估报告 / 学习建议",
      detail: "把结果转化成下一轮计划。",
      tone: "review"
    }
  ] satisfies HeroModule[]
};

export const resumeContent: SceneContent & {
  panel: {
    prompt: string;
    draft: string;
    star: { label: string; content: string }[];
    tips: string[];
  };
} = {
  eyebrow: "Resume Agent",
  title: "智能简历 Agent\n把经历整理成更可表达的优势",
  description: "对话生成、简历润色与 STAR 原则重构，让简历不只是写出来，而是更适合被讲出来。",
  bullets: ["对话式经历梳理", "STAR 原则重构", "简历表达优化"],
  panel: {
    prompt: "描述一下你在秒杀系统里负责过的核心优化。",
    draft:
      "我参与过 Redis 锁优化和缓存重构，主要负责排查热点 Key 导致的击穿问题，并在高峰期做服务稳定性保障。",
    star: [
      {
        label: "S",
        content: "大促高峰出现热点商品缓存击穿，数据库压力急剧上升。"
      },
      {
        label: "T",
        content: "在不影响交易主链路的前提下，稳定推荐与详情查询请求。"
      },
      {
        label: "A",
        content: "引入本地兜底缓存、隔离回源路径，并重构锁失效后的补救流程。"
      },
      {
        label: "R",
        content: "高峰期回源流量显著下降，接口抖动恢复到可控范围。"
      }
    ],
    tips: ["高危词：优化", "建议补充真实量化结果", "面试中优先讲补救链路"]
  }
};

export const searchLearnContent: SceneContent & {
  panel: {
    query: string;
    refinements: string[];
    results: { type: string; title: string; note: string }[];
  };
} = {
  eyebrow: "Search & Learn Agent",
  title: "搜索学习 Agent\n围绕岗位与短板组织学习路径",
  description: "根据岗位目标、知识方向与个人短板，智能推荐视频、文档与学习资料。",
  bullets: ["岗位定向搜索", "视频文档推荐", "学习资料组织"],
  panel: {
    query: "后端面试 Redis 锁失效补救策略 / 热点 Key 保护 / 高并发缓存设计",
    refinements: ["缓存击穿", "本地缓存兜底", "限流与回源隔离"],
    results: [
      {
        type: "视频",
        title: "Redis 热点 Key 与锁失效补救",
        note: "用真实事故链路拆解高并发保护策略"
      },
      {
        type: "文档",
        title: "缓存一致性与回源隔离设计清单",
        note: "适合快速整理成面试时可讲的回答框架"
      },
      {
        type: "学习单",
        title: "后端系统设计补强路径",
        note: "把短板拆成 3 天、7 天、14 天的训练节奏"
      }
    ]
  }
};

export const hallContent: SceneContent & {
  highlights: string[];
  panel: {
    currentQuestion: string;
    candidateAnswer: string;
    followup: string;
    insight: string;
    footer: string[];
    metrics: { label: string; value: string }[];
  };
} = {
  eyebrow: "Interview Hall",
  title: "智能面试大厅\n在真实压力中完成动态训练",
  description: "多模态分析、全双工语音、文本语音双模式与三层记忆机制，共同驱动连续的面试过程。",
  bullets: ["多模态分析", "全双工语音", "Agent 决策思路展示"],
  highlights: ["多模态分析", "全双工语音", "Agent 决策链", "长短期三层记忆机制"],
  panel: {
    currentQuestion: "如果数据库同时抖动，你如何保证推荐主链路仍然可用？",
    candidateAnswer: "先把高成本回源隔离到降级通道，主链路只保留兜底结果与热点缓存命中。",
    followup: "如果兜底结果也过期了，你会在用户体验和系统稳定之间怎么取舍？",
    insight: "Agent 已从技术点追问推进到故障取舍与稳定性决策。",
    footer: ["文本模式", "语音模式", "记忆状态：Hot", "当前轮次：03"],
    metrics: [
      { label: "专注度", value: "97%" },
      { label: "逻辑链路", value: "High" },
      { label: "表达节奏", value: "Stable" }
    ]
  }
};

export const reviewContent: SceneContent & {
  panel: {
    summary: string;
    scores: { label: string; value: string; tone: "good" | "mid" }[];
    suggestions: string[];
    resources: string[];
  };
} = {
  eyebrow: "Review Report",
  title: "赛后复盘\n把结果变成下一轮训练建议",
  description: "输出全维评估报告，并根据表现推荐更有针对性的学习资料与下一步训练方向。",
  bullets: ["全维评估报告", "针对性建议", "学习资料推荐"],
  panel: {
    summary: "你的核心优势在于稳定性意识与链路拆解，但真实案例量化仍然偏弱，容易在追问里失去说服力。",
    scores: [
      { label: "表达清晰度", value: "A-", tone: "good" },
      { label: "证据完整度", value: "B+", tone: "mid" },
      { label: "岗位匹配度", value: "A", tone: "good" }
    ],
    suggestions: ["补充一次真实线上事故案例", "把补救流程压缩成 3 句话讲清", "继续强化缓存一致性问题"],
    resources: ["Redis 高并发保护清单", "系统设计追问 20 题", "高质量复盘表达模板"]
  }
};

export const knowledgeContent: SceneContent & {
  pillars: { title: string; detail: string }[];
  nodes: string[];
} = {
  eyebrow: "Knowledge Engine",
  title: "全岗位覆盖\nGraph 与 RAG 支撑更广的训练场景",
  description: "把岗位、问题、知识点、学习资料与训练路径连接起来，让准备不止停留在单一题库。",
  bullets: ["Graph 知识图谱", "RAG 题库", "多岗位覆盖"],
  pillars: [
    {
      title: "Graph 知识图谱",
      detail: "连接岗位、能力、知识点与训练路径，帮助系统理解问题之间的关联。"
    },
    {
      title: "RAG 题库",
      detail: "面向真实岗位场景组织题目、参考资料和追问链，而不是固定模板。"
    },
    {
      title: "全岗位覆盖",
      detail: "支持技术岗、产品岗、运营岗等不同方向的训练场景。"
    }
  ],
  nodes: ["Java", "前端", "产品", "运营", "测试", "Redis", "系统设计", "增长", "A/B", "数据分析", "校招", "社招", "转岗"]
};

export const ctaContent = {
  eyebrow: "Cloud Bole",
  title: "慧眼识骥\n云见千里",
  description: "从准备到复盘，开启一条更完整的 AI 求职训练路径。",
  primary: {
    label: "立即体验",
    href: legacyLinks.dashboard,
    variant: "primary" as const
  },
  secondary: {
    label: "进入工作台",
    href: legacyLinks.dashboard,
    variant: "secondary" as const
  }
};
