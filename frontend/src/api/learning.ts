import client from './client';

export interface Favorite {
  id: number;
  item_type: string;
  item_name: string;
  item_id: number | null;
  created_at: string;
}

export interface FavoriteToggleResponse {
  favorited: boolean;
  favorite: Favorite | null;
}

export interface Trace {
  id: number;
  action: string;
  target_type: string | null;
  target: string | null;
  created_at: string;
}

export interface UserStats {
  favorites: number;
  consultations: number;
  diagnoses: number;
  recognitions: number;
  total_traces: number;
}

export async function listFavorites(itemType?: string): Promise<{ favorites: Favorite[]; total: number }> {
  const res = await client.get('/favorites', { params: itemType ? { item_type: itemType } : {} });
  return res.data;
}

export async function toggleFavorite(
  itemType: string,
  itemName: string
): Promise<FavoriteToggleResponse> {
  const res = await client.post('/favorites/toggle', { item_type: itemType, item_name: itemName });
  return res.data;
}

export async function removeFavorite(favoriteId: number): Promise<void> {
  await client.delete(`/favorites/${favoriteId}`);
}

export async function listTraces(limit = 50): Promise<Trace[]> {
  const res = await client.get('/traces', { params: { limit } });
  return res.data;
}

export async function getMyStats(): Promise<UserStats> {
  const res = await client.get('/me/stats');
  return res.data;
}
