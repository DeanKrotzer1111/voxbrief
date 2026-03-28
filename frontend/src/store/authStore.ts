/** Global auth state via Zustand. */

import { create } from 'zustand';
import type { User } from '../types';

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  setAuth: (user: User, token: string) => void;
  logout: () => void;
  loadFromStorage: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  isAuthenticated: false,

  setAuth: (user, token) => {
    localStorage.setItem('voxbrief_token', token);
    localStorage.setItem('voxbrief_user', JSON.stringify(user));
    set({ user, token, isAuthenticated: true });
  },

  logout: () => {
    localStorage.removeItem('voxbrief_token');
    localStorage.removeItem('voxbrief_user');
    set({ user: null, token: null, isAuthenticated: false });
  },

  loadFromStorage: () => {
    const token = localStorage.getItem('voxbrief_token');
    const userJson = localStorage.getItem('voxbrief_user');
    if (token && userJson) {
      try {
        const user = JSON.parse(userJson) as User;
        set({ user, token, isAuthenticated: true });
      } catch {
        localStorage.removeItem('voxbrief_token');
        localStorage.removeItem('voxbrief_user');
      }
    }
  },
}));
