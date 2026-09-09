import client from './client';

export interface DailyTrendPoint {
  date: string;
  consultations: number;
  diagnoses: number;
  recognitions: number;
}

export interface HotItem {
  name: string;
  count: number;
}

export interface DashboardData {
  total_users: number;
  total_sessions: number;
  total_messages: number;
  total_nodes: number;
  total_links: number;
  node_counts: Record<string, number>;
  consultations: number;
  diagnoses: number;
  recognitions: number;
  trend: DailyTrendPoint[];
  hot_formulas: HotItem[];
  hot_herbs: HotItem[];
  hot_syndromes: HotItem[];
}

export async function getDashboard(): Promise<DashboardData> {
  const res = await client.get('/dashboard');
  return res.data;
}
