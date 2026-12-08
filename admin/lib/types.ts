export const RANGES = [7, 28, 90] as const;
export type Range = (typeof RANGES)[number];

export type Totals = {
  users: number;
  newUsers: number;
  sessions: number;
  views: number;
  avgSessionSec: number;
  engagementRate: number; // 0-1
  revenue: number; // AdSense revenue linked into GA4, in Dashboard.currency
  adImpressions: number;
  adClicks: number;
};

export type Row = { name: string; value: number };

export type Dashboard = {
  source: "ga4" | "sample";
  range: Range;
  realtimeUsers: number | null;
  current: Totals;
  previous: Totals;
  currency: string; // GA4 property currency, e.g. "USD"
  daily: { date: string; users: number; views: number; revenue: number }[]; // date = YYYY-MM-DD
  pages: { path: string; views: number; users: number }[];
  earners: { path: string; revenue: number; views: number }[]; // pages by ad revenue
  channels: Row[]; // sessions
  sources: Row[]; // sessions
  countries: Row[]; // users
  devices: Row[]; // users
  error?: string;
};

export type Health = {
  run: { at: string; ok: boolean; url: string } | null; // last completed data-workflow run
  lastNewPolls: string | null; // ISO time data/polls.csv last changed
};
