import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react';
import * as SecureStore from 'expo-secure-store';

import { login as apiLogin, type AuthUser } from '@/api/auth';
import { setAuthToken, setUnauthorizedHandler } from '@/api/client';

const TOKEN_KEY = 'stockapp.token';
const USER_KEY = 'stockapp.user';

type AuthState = {
  isLoading: boolean;
  token: string | null;
  user: AuthUser | null;
  signIn: (username: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
};

const AuthContext = createContext<AuthState | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [isLoading, setIsLoading] = useState(true);
  const [token, setToken] = useState<string | null>(null);
  const [user, setUser] = useState<AuthUser | null>(null);

  const signOut = useCallback(async () => {
    setAuthToken(null);
    setToken(null);
    setUser(null);
    await SecureStore.deleteItemAsync(TOKEN_KEY);
    await SecureStore.deleteItemAsync(USER_KEY);
  }, []);

  // Restore a saved session on launch.
  useEffect(() => {
    (async () => {
      try {
        const savedToken = await SecureStore.getItemAsync(TOKEN_KEY);
        const savedUser = await SecureStore.getItemAsync(USER_KEY);
        if (savedToken) {
          setAuthToken(savedToken);
          setToken(savedToken);
          if (savedUser) setUser(JSON.parse(savedUser) as AuthUser);
        }
      } finally {
        setIsLoading(false);
      }
    })();
  }, []);

  // If any request returns 401, drop the session.
  useEffect(() => {
    setUnauthorizedHandler(() => {
      void signOut();
    });
    return () => setUnauthorizedHandler(null);
  }, [signOut]);

  const signIn = useCallback(async (username: string, password: string) => {
    const res = await apiLogin(username, password);
    setAuthToken(res.accessToken);
    setToken(res.accessToken);
    setUser(res.user);
    await SecureStore.setItemAsync(TOKEN_KEY, res.accessToken);
    await SecureStore.setItemAsync(USER_KEY, JSON.stringify(res.user));
  }, []);

  return (
    <AuthContext.Provider value={{ isLoading, token, user, signIn, signOut }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within an AuthProvider');
  return ctx;
}
