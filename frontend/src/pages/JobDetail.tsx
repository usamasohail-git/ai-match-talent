import { useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { jobsApi, matchingApi } from '@/lib/api';
import { MapPin, DollarSign, Clock, Users, Briefcase, CheckCircle } from 'lucide-react';
import toast from 'react-hot-toast';

export default function JobDetail() {
  const { id } = useParams<{ id: string }>();
  const { data, isLoading } = useQuery({ queryKey: ['job', id], queryFn: () => jobsApi.get(id!) });
  const job = data?.data;

  const handleApply = async () => {
    try {
      await matchingApi.apply({ job_id: id! });
      toast.success('Application submitted!');
    } catch (err: any) {
      toast.error(err.response?.data?.error?.message || 'Application failed');
    }
  };

  if (isLoading) return <div className="card animate-pulse h-96" />;
  if (!job) return <div className="card text-center py-16"><p className="text-gray-400">Job not found</p></div>;

  return (
    <div className="max-w-4xl">
      <div className="card mb-6">
        <div className="flex items-start justify-between mb-6">
          <div>
            <h1 className="text-2xl font-bold">{job.title}</h1>
            <div className="flex items-center gap-4 mt-2 text-sm text-gray-400">
              {job.location && <span className="flex items-center gap-1"><MapPin className="w-4 h-4" />{job.location}</span>}
              <span className="flex items-center gap-1"><Clock className="w-4 h-4" />{job.employment_type}</span>
              <span className="flex items-center gap-1"><Users className="w-4 h-4" />{job.application_count || 0} applicants</span>
            </div>
          </div>
          <button onClick={handleApply} className="btn-primary">Apply Now</button>
        </div>
        {job.show_salary && job.salary_min && (
          <div className="flex items-center gap-2 p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 mb-6">
            <DollarSign className="w-5 h-5 text-emerald-400" />
            <span className="text-emerald-400 font-medium">${Math.round(job.salary_min/1000)}k - ${Math.round(job.salary_max/1000)}k {job.salary_currency}</span>
          </div>
        )}
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <div className="card"><h2 className="text-lg font-semibold mb-3">Description</h2><p className="text-gray-300 leading-relaxed whitespace-pre-line">{job.description}</p></div>
          {job.responsibilities?.length > 0 && (
            <div className="card"><h2 className="text-lg font-semibold mb-3">Responsibilities</h2><ul className="space-y-2">{job.responsibilities.map((r: string, i: number) => <li key={i} className="flex items-start gap-2 text-gray-300"><CheckCircle className="w-4 h-4 text-brand-400 mt-1 flex-shrink-0" />{r}</li>)}</ul></div>
          )}
          {job.requirements?.length > 0 && (
            <div className="card"><h2 className="text-lg font-semibold mb-3">Requirements</h2><ul className="space-y-2">{job.requirements.map((r: string, i: number) => <li key={i} className="flex items-start gap-2 text-gray-300"><CheckCircle className="w-4 h-4 text-emerald-400 mt-1 flex-shrink-0" />{r}</li>)}</ul></div>
          )}
        </div>
        <div className="space-y-6">
          {job.required_skills?.length > 0 && (
            <div className="card"><h2 className="text-lg font-semibold mb-3">Required Skills</h2><div className="flex flex-wrap gap-2">{job.required_skills.map((s: string, i: number) => <span key={i} className="badge-brand">{s}</span>)}</div></div>
          )}
          {job.tech_stack?.length > 0 && (
            <div className="card"><h2 className="text-lg font-semibold mb-3">Tech Stack</h2><div className="flex flex-wrap gap-2">{job.tech_stack.map((t: string, i: number) => <span key={i} className="badge-info">{t}</span>)}</div></div>
          )}
          {job.benefits?.length > 0 && (
            <div className="card"><h2 className="text-lg font-semibold mb-3">Benefits</h2><ul className="space-y-2">{job.benefits.map((b: string, i: number) => <li key={i} className="text-sm text-gray-300 flex items-center gap-2"><span className="w-1.5 h-1.5 rounded-full bg-brand-400" />{b}</li>)}</ul></div>
          )}
        </div>
      </div>
    </div>
  );
}
