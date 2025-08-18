import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { jobsApi } from '@/lib/api';
import { Briefcase, MapPin, DollarSign, Clock } from 'lucide-react';
import { motion } from 'framer-motion';

export default function Jobs() {
  const [page, setPage] = useState(1);
  const { data, isLoading } = useQuery({ queryKey: ['jobs', page], queryFn: () => jobsApi.list(page) });
  const jobs = data?.data || [];

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div><h1 className="text-3xl font-bold">Job Listings</h1><p className="text-gray-400 mt-1">Browse active opportunities</p></div>
      </div>
      {isLoading ? (
        <div className="grid gap-4">{[1,2,3].map(i => <div key={i} className="card animate-pulse h-32" />)}</div>
      ) : jobs.length === 0 ? (
        <div className="card text-center py-16"><Briefcase className="w-12 h-12 text-gray-600 mx-auto mb-4" /><p className="text-gray-400">No jobs posted yet</p></div>
      ) : (
        <div className="grid gap-4">
          {jobs.map((job: any, i: number) => (
            <motion.div key={job.id} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }}>
              <Link to={`/jobs/${job.id}`} className="card glass-hover block">
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="text-lg font-semibold">{job.title}</h3>
                    <div className="flex items-center gap-4 mt-2 text-sm text-gray-400">
                      {job.location && <span className="flex items-center gap-1"><MapPin className="w-4 h-4" />{job.location}</span>}
                      <span className="flex items-center gap-1"><Clock className="w-4 h-4" />{job.employment_type}</span>
                      {job.show_salary && job.salary_min && <span className="flex items-center gap-1"><DollarSign className="w-4 h-4" />{Math.round(job.salary_min/1000)}k - {Math.round(job.salary_max/1000)}k</span>}
                    </div>
                  </div>
                  <span className="badge-brand">{job.experience_level || 'Any level'}</span>
                </div>
              </Link>
            </motion.div>
          ))}
        </div>
      )}
      <div className="flex justify-center gap-3 mt-8">
        <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1} className="btn-ghost disabled:opacity-30">Previous</button>
        <span className="px-4 py-2 text-sm text-gray-400">Page {page}</span>
        <button onClick={() => setPage(p => p + 1)} disabled={jobs.length < 20} className="btn-ghost disabled:opacity-30">Next</button>
      </div>
    </div>
  );
}
