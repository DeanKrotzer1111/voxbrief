/** Auth API service. */

import api from './api';
import type { TokenResponse, User } from '../types';

export const authApi = {
  register: async (payload: {
    email: string;
    full_name: string;
    password: string;
  }): Promise<TokenResponse> => {
    const { data } = await api.post('/auth/register', payload);
    return data;
  },

  login: async (payload: {
    email: string;
    password: string;
  }): Promise<TokenResponse> => {
    const { data } = await api.post('/auth/login', payload);
    return data;
  },

  getProfile: async (): Promise<User> => {
    const { data } = await api.get('/auth/me');
    return data;
  },
};
