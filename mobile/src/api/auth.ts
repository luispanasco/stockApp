import { api } from './client';

export type AuthUser = {
  id: number;
  name: string | null;
  username: string | null;
  jobRole: string | null;
  role: string;
};

export type LoginResponse = {
  accessToken: string;
  tokenType: string;
  user: AuthUser;
};

export async function login(username: string, password: string): Promise<LoginResponse> {
  const { data } = await api.post<LoginResponse>('/auth/login', { username, password });
  return data;
}
