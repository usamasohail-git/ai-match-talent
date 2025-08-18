import { useQuery } from '@tanstack/react-query';
import { matchingApi } from '@/lib/api';
import { Sparkles } from 'lucide-react';
import { motion } from 'framer-motion';

export default function Matches() {
  const { data, isLoading } = useQuery({ queryKey: ['matches'], queryFn: () => matchingApi.getMyMatches() });
  const matches = data?.data || [];

  return (
    <div>
      <div className="mb-8"><h1 className="text-3xl font-bold">My Matches</h1><p className="text-gray-400 mt-1">AI-powered matches based on your profile</p></div>
      {isLoading ? (
        <div className="grid gap-4">{[1,2,3].map(i => <div key={i} className="card animate-pulse h-24" />)}</div>
      ) : matches.length === 0 ? (
        <div className="card text-center py-16"><Sparkles className="w-12 h-12 text-gray-600 mx-auto mb-4" /><p className="text-gray-400">No matches yet. Complete your profile to get started!</p></div>
      ) : (
        <div className="grid gap-4">
          {matches.map((match: any, i: number) => (
            <motion.div key={match.id} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }} className="card glass-hover">
              <div className="flex items-center justify-between">
                <div><p className="font-medium">Job: {match.job_id}</p><p className="text-sm text-gray-400">Match ID: {match.id}</p></div>
                <div className="text-right">
                  <div className="text-2xl font-bold gradient-text">{Math.round(match.overall_score)}%</div>
                  <p className="text-xs text-gray-500">Match Score</p>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}
