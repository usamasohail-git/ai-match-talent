import { useQuery } from '@tanstack/react-query';
import { adminApi } from '@/lib/api';
import { Users, Briefcase, TrendingUp, Shield } from 'lucide-react';
import { motion } from 'framer-motion';

export default function AdminDashboard() {
  const { data: statsData, isLoading } = useQuery({ queryKey: ['admin-stats'], queryFn: () => adminApi.stats() });
  const stats = statsData?.data;

  const cards = [
    { icon: Users, label: 'Total Users', value: stats?.total_users ?? '—', color: 'from-brand-500 to-purple-500' },
    { icon: Users, label: 'Candidates', value: stats?.candidates ?? '—', color: 'from-emerald-500 to-teal-500' },
    { icon: Shield, label: 'Recruiters', value: stats?.recruiters ?? '—', color: 'from-amber-500 to-orange-500' },
    { icon: Briefcase, label: 'Active Jobs', value: stats?.active_jobs ?? '—', color: 'from-pink-500 to-rose-500' },
  ];

  return (
    <div>
      <div className="mb-8"><h1 className="text-3xl font-bold">Admin Dashboard</h1><p className="text-gray-400 mt-1">Platform overview and management</p></div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {cards.map((card, i) => (
          <motion.div key={i} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.1 }} className="card">
            <div className={`w-11 h-11 rounded-xl bg-gradient-to-br ${card.color} flex items-center justify-center mb-4`}><card.icon className="w-5 h-5 text-white" /></div>
            <p className="text-sm text-gray-400">{card.label}</p>
            <p className="text-3xl font-bold mt-1">{isLoading ? '...' : card.value}</p>
          </motion.div>
        ))}
      </div>
      <div className="card"><h2 className="text-lg font-semibold mb-4">Platform Management</h2><p className="text-gray-400 text-sm">User management, feature flags, and system monitoring coming soon.</p></div>
    </div>
  );
}
