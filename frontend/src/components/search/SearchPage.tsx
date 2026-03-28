import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { Search, Clock } from 'lucide-react';
import { Link } from 'react-router-dom';
import api from '../../services/api';
import { formatTimestamp } from '../../utils/format';
import type { SearchResponse } from '../../types';

export default function SearchPage() {
  const [query, setQuery] = useState('');

  const searchMutation = useMutation({
    mutationFn: async (q: string) => {
      const { data } = await api.post<SearchResponse>('/search', {
        query: q,
        limit: 20,
      });
      return data;
    },
  });

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      searchMutation.mutate(query);
    }
  };

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Search Meetings</h1>
        <p className="text-sm text-gray-500">
          Semantic search across all meeting transcripts
        </p>
      </div>

      {/* Search input */}
      <form onSubmit={handleSearch} className="mb-8">
        <div className="relative">
          <Search className="absolute left-4 top-3.5 h-5 w-5 text-gray-400" />
          <input
            type="text"
            className="block w-full rounded-xl border border-gray-300 bg-white py-3 pl-12 pr-4 text-lg shadow-sm placeholder:text-gray-400 focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-500"
            placeholder="Search for topics, decisions, or keywords..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button
            type="submit"
            className="btn-primary absolute right-2 top-1.5"
            disabled={searchMutation.isPending}
          >
            {searchMutation.isPending ? 'Searching...' : 'Search'}
          </button>
        </div>
      </form>

      {/* Results */}
      {searchMutation.data && (
        <div>
          <p className="mb-4 text-sm text-gray-500">
            {searchMutation.data.total} results for "{searchMutation.data.query}"
          </p>
          <div className="space-y-4">
            {searchMutation.data.results.map((result, i) => (
              <Link
                key={i}
                to={`/meetings/${result.meeting_id}`}
                className="card block transition-shadow hover:shadow-md"
              >
                <div className="mb-2 flex items-center justify-between">
                  <h3 className="font-medium text-brand-700">
                    {result.meeting_title}
                  </h3>
                  <span className="rounded-full bg-brand-50 px-2 py-0.5 text-xs font-medium text-brand-700">
                    {Math.round(result.relevance_score * 100)}% match
                  </span>
                </div>
                <p className="text-sm text-gray-700">{result.segment_text}</p>
                <div className="mt-2 flex items-center gap-3 text-xs text-gray-400">
                  <span className="font-medium">{result.speaker_label}</span>
                  <span className="flex items-center gap-1">
                    <Clock className="h-3 w-3" />
                    {formatTimestamp(result.start_time)} -{' '}
                    {formatTimestamp(result.end_time)}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}

      {searchMutation.data?.results.length === 0 && (
        <div className="py-16 text-center text-gray-400">
          <Search className="mx-auto mb-3 h-12 w-12" />
          <p>No results found</p>
          <p className="mt-1 text-sm">Try different keywords or phrasing</p>
        </div>
      )}
    </div>
  );
}
