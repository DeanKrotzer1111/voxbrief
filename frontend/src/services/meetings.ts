/** Meeting API service. */

import api from './api';
import type { Meeting, MeetingListItem, PaginatedResponse } from '../types';

export const meetingsApi = {
  list: async (params?: {
    page?: number;
    per_page?: number;
    search?: string;
    status_filter?: string;
  }): Promise<PaginatedResponse<MeetingListItem>> => {
    const { data } = await api.get('/meetings', { params });
    return data;
  },

  get: async (id: number): Promise<Meeting> => {
    const { data } = await api.get(`/meetings/${id}`);
    return data;
  },

  create: async (payload: {
    title: string;
    description?: string;
    team_id?: number;
  }): Promise<Meeting> => {
    const { data } = await api.post('/meetings', payload);
    return data;
  },

  update: async (
    id: number,
    payload: Partial<Pick<Meeting, 'title' | 'description' | 'status'>>,
  ): Promise<Meeting> => {
    const { data } = await api.patch(`/meetings/${id}`, payload);
    return data;
  },

  delete: async (id: number): Promise<void> => {
    await api.delete(`/meetings/${id}`);
  },

  uploadAudio: async (id: number, file: File): Promise<Meeting> => {
    const formData = new FormData();
    formData.append('file', file);
    const { data } = await api.post(`/meetings/${id}/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return data;
  },

  process: async (id: number): Promise<Meeting> => {
    const { data } = await api.post(`/meetings/${id}/process`);
    return data;
  },

  exportMarkdown: async (id: number): Promise<string> => {
    const { data } = await api.get(`/meetings/${id}/export/markdown`);
    return data.content;
  },

  exportPdf: async (id: number): Promise<string> => {
    const { data } = await api.get(`/meetings/${id}/export/pdf`);
    return data.content;
  },
};
