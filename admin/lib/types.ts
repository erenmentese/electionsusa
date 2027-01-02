export const RANGES = [7, 28, 90] as const;
export type Range = (typeof RANGES)[number];

// AdSense was linked to GA4 on this day; GA4 holds no ad revenue from before it.
export const AD_DATA_SINCE = "2026-12-08";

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
  adDays: number; // days of the range whose ad revenue is in (since AD_DATA_SINCE, without the newest day or two)
  adRevenue: number; // ad revenue on those days
  adViews: number; // page views on those days: the only fair denominator for RPM
  adComparable: boolean; // the previous range lies wholly after AD_DATA_SINCE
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
