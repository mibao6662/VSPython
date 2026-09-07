import client from './client';

export interface TokenResponse {
  access_token: string;
  token_type: string;
  username: string;
}

export async function register(username: string, password: string): Promise<TokenResponse> {
  const res = await client.post('/auth/register', { username, password });
  return res.data;
}

export async function login(username: string, password: string): Promise<TokenResponse> {
  const res = await client.post('/auth/login', { username, password });
  return res.data;
}
