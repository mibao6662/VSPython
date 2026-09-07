import client from './client';

export interface HerbDetail {
  name: string;
  properties: string;
  meridian_entry: string;
  functions: string;
  typical_formulas: string;
}

export interface HerbRecognizeResult {
  recognized_name: string;
  details: HerbDetail | null;
  source: 'database' | 'deepseek' | 'placeholder' | 'need_manual_input' | 'manual' | 'local_model' | 'deepseek_vision' | 'image_cache';
}

export async function recognizeHerb(file: File, herbName?: string): Promise<HerbRecognizeResult> {
  const form = new FormData();
  form.append('file', file);
  if (herbName) form.append('herb_name', herbName);
  const res = await client.post('/herb/recognize', form);
  return res.data;
}
