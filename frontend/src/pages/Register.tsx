import { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useAuthStore } from '@/stores/authStore';
import { Sparkles, Mail, Lock, User } from 'lucide-react';
import toast from 'react-hot-toast';

export default function Register() {
  const [searchParams] = useSearchParams();
  const [form, setForm] = useState({ email: '', password: '', first_name: '', last_name: '', role: searchParams.get('role') || 'candidate' });
  const { register, isLoading } = useAuthStore();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await register(form);
      toast.success('Account created!');
      navigate('/dashboard');
    } catch (err: any) {
      toast.error(err.response?.data?.error?.message || 'Registration failed');
    }
  };

  const update = (field: string, value: string) => setForm(prev => ({ ...prev, [field]: value }));

  return (
    <div className="min-h-screen flex items-center justify-center px-6 relative">
      <div className="absolute inset-0 overflow-hidden"><div className="absolute top-1/3 right-1/4 w-96 h-96 bg-purple-600/10 rounded-full blur-[128px]" /></div>
      <div className="relative w-full max-w-md">
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2 mb-6"><div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center"><Sparkles className="w-5 h-5 text-white" /></div><span className="text-xl font-bold">AI Talent Match</span></Link>
          <h1 className="text-2xl font-bold">Create your account</h1>
          <p className="text-gray-400 mt-1">Join the AI-powered hiring revolution</p>
        </div>
        <form onSubmit={handleSubmit} className="card space-y-4">
          <div className="flex gap-3">
            <button type="button" onClick={() => update('role', 'candidate')} className={`flex-1 py-3 rounded-xl font-medium transition-all ${form.role === 'candidate' ? 'bg-brand-600 text-white' : 'bg-white/5 text-gray-400 hover:bg-white/10'}`}>Candidate</button>
            <button type="button" onClick={() => update('role', 'recruiter')} className={`flex-1 py-3 rounded-xl font-medium transition-all ${form.role === 'recruiter' ? 'bg-brand-600 text-white' : 'bg-white/5 text-gray-400 hover:bg-white/10'}`}>Recruiter</button>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div><label className="block text-sm font-medium text-gray-300 mb-1">First Name</label><input value={form.first_name} onChange={e => update('first_name', e.target.value)} className="input" placeholder="John" required /></div>
            <div><label className="block text-sm font-medium text-gray-300 mb-1">Last Name</label><input value={form.last_name} onChange={e => update('last_name', e.target.value)} className="input" placeholder="Doe" required /></div>
          </div>
          <div><label className="block text-sm font-medium text-gray-300 mb-1">Email</label><input type="email" value={form.email} onChange={e => update('email', e.target.value)} className="input" placeholder="you@example.com" required /></div>
          <div><label className="block text-sm font-medium text-gray-300 mb-1">Password</label><input type="password" value={form.password} onChange={e => update('password', e.target.value)} className="input" placeholder="Min 8 chars, uppercase, lowercase, digit" required minLength={8} /></div>
          <button type="submit" disabled={isLoading} className="btn-primary w-full disabled:opacity-50">{isLoading ? 'Creating account...' : 'Create Account'}</button>
        </form>
        <p className="text-center text-sm text-gray-400 mt-6">Already have an account? <Link to="/login" className="text-brand-400 hover:underline">Sign in</Link></p>
      </div>
    </div>
  );
}
