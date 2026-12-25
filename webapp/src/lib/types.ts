export type Option = { key: "a" | "b" | "c" | "d"; text: string };

export type Question = {
  id: number;
  text: string;
  options: Option[];
  period: string | null;
  topic: string | null;
  difficulty: number;
  image: string | null;
  chosen?: string;
};

/** Davr oroli (bosh sahifa) */
export type Island = {
  key: number; name: string; grade: string; art: "ziggurat" | "fortress" | "registon" | "ship" | "rocket";
  percent: number; topics: number; topics_done: number;
  next: { id: number; name: string; solved: number; goal: number } | null;
};
export type IslandTopic = {
  id: number; name: string; total: number; solved: number; goal: number; done: boolean;
  percent: number; accuracy: number | null; weak: boolean;
};
export type IslandDetail = Island & { books: { title: string; topics: IslandTopic[] }[] };

export type Quest = { key: "savol" | "oyin" | "karta"; title: string; done: number; goal: number };
export type Quests = { items: Quest[]; chest: { ready: boolean; opened: boolean; gems: number; xp: number } };
export type Level = { level: number; xp: number; left: number; percent: number };

export type Home = {
  user: {
    name: string; is_admin: boolean; streak: number; streak_best: number;
    reminder_enabled: boolean; reminder_time: string;
    level: Level; gems: number; freezes: number; freeze_max: number; freeze_cost: number;
  };
  today: { done: number; goal: number };
  week: { xp: number; rank: number | null; days: { date: string; weekday: number; active: boolean }[] };
  totals: { answers: number; correct: number };
  league: { tier: number; name: string };
  due_count: number;
  cards: { due: number; new_left: number };
  quests: Quests;
  islands: Island[];
  current: number;
  exam: { name: string; count: number; minutes: number } | null;
  history_today: { year: number | null; title: string; text: string }[];
  mastery: number;
  recommendation: Recommendation | null;
};

export type AnswerResult = {
  is_correct: boolean;
  correct_option: string;
  explanation: string;
  source: string;
  xp: number;
  streak: number;
  streak_increased: boolean;
  today_done: number;
  goal: number;
  goal_reached: boolean;
  referral_bonus: number;
};

export type LessonFinish = {
  correct: number; total: number; xp: number; gems: number; gems_total: number; streak: number; quests: Quests;
};

export type Rating = {
  league: { tier: number; name: string; next: string | null; promote: number; min_xp: number; all: string[] };
  rows: { rank: number; name: string; xp: number; is_me: boolean }[];
  me: { rank: number | null; xp: number };
  last: { rank: number | null; xp: number; gems: number; from: string; to: string; to_tier: number; moved: number } | null;
  ends_at: string;
};

export type Referrals = {
  link: string; min_answers: number; xp_inviter: number; xp_invited: number;
  invited: number; active: number; earned_xp: number;
  friends: { name: string; joined_at: string; active: boolean }[];
};

/** Mavzu bo‘yicha natija */
export type TopicProgress = {
  id: number; name: string; period: string | null; total: number; mastered: number; answered: number;
  attempts: number; percent: number; accuracy: number | null;
};
export type Recommendation = TopicProgress & { kind: "weak" | "new" };
export type Progress = {
  overall: number; mastered: number; total: number;
  periods: { id: number; name: string; percent: number; total: number; topics: TopicProgress[] }[];
  weak: TopicProgress[];
  recommendation: Recommendation | null;
};

/** /api/v1/path — "Tarix yo‘lingiz" */
export type FactPath = {
  total: number;
  mastered: number;
  davrlar: { name: string; total: number; mastered: number; started: number }[];
  sections: { tur: "sana" | "shaxs" | "atama" | "joy" | "urush" | "asar"; label: string; total: number }[];
};

/** /api/v1/cards/summary — bo'limlar bo'yicha takrorlash holati */
export type CardsSummary = {
  sections: Record<string, { total: number; mastered: number; learning: number; due: number }>;
  due: number;
  new_left: number;
  new_per_day: number;
};
