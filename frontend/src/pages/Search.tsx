import { useState } from 'react';
import { searchApi } from '@/lib/api';
import { Search as SearchIcon, Briefcase, Users } from 'lucide-react';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';

export default function Search() {
  const [query, setQuery] = useState('');
  const [tab, setTab] = useState<'jobs' | 'candidates'>('jobs');
  const [results, setResults] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    try {
      const { data } = tab === 'jobs' ? await searchApi.searchJobs(query) : await searchApi.searchCandidates(query);
      setResults(data.results || []);
    } catch {
      toast.error('Search failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="mb-8"><h1 className="text-3xl font-bold">Semantic Search</h1><p className="text-gray-400 mt-1">Search using natural language — powered by AI</p></div>
      <div className="card mb-6">
        <div className="flex gap-3 mb-4">
          <button onClick={() => setTab('jobs')} className={`flex items-center gap-2 px-4 py-2 rounded-xl font-medium transition-all ${tab === 'jobs' ? 'bg-brand-600 text-white' : 'bg-white/5 text-gray-400 hover:bg-white/10'}`}><Briefcase className="w-4 h-4" />Jobs</button>
          <button onClick={() => setTab('candidates')} className={`flex items-center gap-2 px-4 py-2 rounded-xl font-medium transition-all ${tab === 'candidates' ? 'bg-brand-600 text-white' : 'bg-white/5 text-gray-400 hover:bg-white/10'}`}><Users className="w-4 h-4" />Candidates</button>
        </div>
        <form onSubmit={handleSearch} className="flex gap-3">
          <div className="relative flex-1">
            <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
            <input value={query} onChange={e => setQuery(e.target.value)} className="input pl-11" placeholder={tab === 'jobs' ? 'e.g. "senior fullstack engineer remote React"' : 'e.g. "machine learning engineer with PyTorch experience"'} />
          </div>
          <button type="submit" disabled={loading} className="btn-primary">{loading ? 'Searching...' : 'Search'}</button>
        </form>
      </div>
      {results.length > 0 && (
        <div className="space-y-3">
          {results.map((r: any, i: number) => (
            <motion.div key={r.entity_id} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }} className="card glass-hover flex items-center justify-between">
              <div><p className="font-medium">{r.entity_type}: {r.entity_id.slice(0, 8)}...</p></div>
              <div className="text-right"><span className="text-lg font-bold text-brand-400">{Math.round(r.score)}%</span><p className="text-xs text-gray-500">relevance</p></div>
            </motion.div>
          ))}
        </div>
      )}
      {results.length === 0 && query && !loading && <div className="card text-center py-12"><p className="text-gray-400">No results found. Try a different query.</p></div>}
    </div>
  );
}
