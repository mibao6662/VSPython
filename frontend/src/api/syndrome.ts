import client from './client';

export interface SyndromeResult {
  syndrome: string;
  confidence: number;
  matched: string[];
  formulas: string[];
  herbs: string[];
}

export interface DiagnoseResponse {
  results: SyndromeResult[];
  ai_note: string | null;
}

export async function diagnose(symptoms: string[]): Promise<DiagnoseResponse> {
  const res = await client.post('/syndrome/diagnose', { symptoms });
  return res.data;
}
