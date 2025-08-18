import { useAuthStore } from '@/stores/authStore';
import { Briefcase, Users, Sparkles, TrendingUp, FileText, Bell } from 'lucide-react';
import { motion } from 'framer-motion';

const candidateCards = [
  { icon: Sparkles, title: 'AI Matches', value: '12', desc: 'New matches this week', color: 'from-brand-500 to-purple-500' },
  { icon: FileText, title: 'Applications', value: '5', desc: 'Active applications', color: 'from-emerald-500 to-teal-500' },
  { icon: TrendingUp, title: 'Profile Views', value: '47', desc: 'Last 30 days', color: 'from-amber-500 to-orange-500' },
  { icon: Bell, title: 'Notifications', value: '3', desc: 'Unread', color: 'from-pink-500 to-rose-500' },
];

const recruiterCards = [
  { icon: Briefcase, title: 'Active Jobs', value: '8', desc: 'Currently posted', color: 'from-brand-500 to-purple-500' },
  { icon: Users, title: 'Candidates', value: '156', desc: 'Total matches', color: 'from-emerald-500 to-teal-500' },
  { icon: FileText, title: 'Applications', value: '34', desc: 'Pending review', color: 'from-amber-500 to-orange-500' },
  { icon: TrendingUp, title: 'Hire Rate', value: '23%', desc: 'This quarter', color: 'from-pink-500 to-rose-500' },
];

export default function Dashboard() {
  const { user } = useAuthStore();
  const cards = user?.role === 'recruiter' ? recruiterCards : candidateCards;

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold">Welcome back, {user?.first_name} 👋</h1>
        <p className="text-gray-400 mt-1">Here's what's happening with your {user?.role === 'recruiter' ? 'hiring' : 'job search'}</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {cards.map((card, i) => (
          <motion.div key={i} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.1 }} className="card glass-hover">
            <div className={`w-11 h-11 rounded-xl bg-gradient-to-br ${card.color} flex items-center justify-center mb-4`}>
              <card.icon className="w-5 h-5 text-white" />
            </div>
            <p className="text-sm text-gray-400">{card.title}</p>
            <p className="text-3xl font-bold mt-1">{card.value}</p>
            <p className="text-xs text-gray-500 mt-1">{card.desc}</p>
          </motion.div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Recent Activity</h2>
          <div className="space-y-3">
            {['New match: Senior React Developer at TechCorp', 'Application viewed by Hiring Manager', 'Profile completeness increased to 85%'].map((item, i) => (
              <div key={i} className="flex items-center gap-3 p-3 rounded-xl bg-white/5">
                <div className="w-2 h-2 rounded-full bg-brand-400" />
                <span className="text-sm text-gray-300">{item}</span>
              </div>
            ))}
          </div>
        </div>
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Quick Actions</h2>
          <div className="grid grid-cols-2 gap-3">
            {[{ label: 'Upload Resume', icon: FileText }, { label: 'Browse Jobs', icon: Briefcase }, { label: 'View Matches', icon: Sparkles }, { label: 'Edit Profile', icon: Users }].map((action, i) => (
              <button key={i} className="flex items-center gap-3 p-4 rounded-xl bg-white/5 hover:bg-white/10 transition-all text-left">
                <action.icon className="w-5 h-5 text-brand-400" />
                <span className="text-sm font-medium">{action.label}</span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
