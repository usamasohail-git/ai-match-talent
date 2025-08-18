import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Sparkles, Zap, Shield, Users, ArrowRight, ChevronRight, Star } from 'lucide-react';

const features = [
  { icon: Sparkles, title: 'AI-Powered Matching', description: 'Multi-layer matching engine with semantic analysis, skill scoring, and explainable results.' },
  { icon: Zap, title: 'Smart Resume Parsing', description: 'Upload your resume and our AI extracts skills, experience, and generates a rich persona.' },
  { icon: Shield, title: 'Privacy First', description: 'End-to-end encryption, role-based access control, and GDPR-compliant data handling.' },
  { icon: Users, title: 'Two-Sided Platform', description: 'Candidates discover opportunities. Recruiters find top talent. AI connects them.' },
];

const stats = [
  { value: '95%', label: 'Match Accuracy' },
  { value: '<2s', label: 'Search Speed' },
  { value: '50K+', label: 'Job Listings' },
  { value: '120K+', label: 'Candidates' },
];

export default function Landing() {
  return (
    <div className="min-h-screen bg-surface overflow-hidden">
      {/* Nav */}
      <nav className="fixed top-0 w-full z-50 glass border-b border-white/5">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center"><Sparkles className="w-5 h-5 text-white" /></div>
            <span className="text-lg font-bold">AI Talent Match</span>
          </div>
          <div className="flex items-center gap-4">
            <Link to="/login" className="btn-ghost text-sm">Sign In</Link>
            <Link to="/register" className="btn-primary text-sm">Get Started <ArrowRight className="inline w-4 h-4 ml-1" /></Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="relative pt-32 pb-20 px-6">
        <div className="absolute inset-0 overflow-hidden">
          <div className="absolute top-20 left-1/4 w-96 h-96 bg-brand-600/20 rounded-full blur-[128px]" />
          <div className="absolute bottom-20 right-1/4 w-96 h-96 bg-purple-600/15 rounded-full blur-[128px]" />
        </div>
        <div className="relative max-w-5xl mx-auto text-center">
          <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8 }}>
            <div className="inline-flex items-center gap-2 px-4 py-2 glass rounded-full text-sm text-brand-400 mb-8">
              <Star className="w-4 h-4" /> AI-Powered Talent Matchmaking Platform
            </div>
            <h1 className="text-5xl md:text-7xl font-extrabold leading-tight mb-6">
              Find Your <span className="gradient-text">Perfect Match</span><br />in Tech
            </h1>
            <p className="text-xl text-gray-400 max-w-2xl mx-auto mb-10 leading-relaxed">
              Our AI analyzes skills, experience, and cultural fit to connect candidates with their ideal roles — and recruiters with top talent.
            </p>
            <div className="flex items-center justify-center gap-4">
              <Link to="/register" className="btn-primary text-lg px-8 py-4 rounded-2xl shadow-lg shadow-brand-600/25">
                Start Matching <ArrowRight className="inline w-5 h-5 ml-2" />
              </Link>
              <Link to="/register?role=recruiter" className="btn-secondary text-lg px-8 py-4 rounded-2xl">
                I'm Hiring <ChevronRight className="inline w-5 h-5 ml-1" />
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Stats */}
      <section className="py-16 px-6 border-y border-white/5">
        <div className="max-w-5xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-8">
          {stats.map((s, i) => (
            <motion.div key={i} initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.1 }} viewport={{ once: true }} className="text-center">
              <div className="text-4xl font-extrabold gradient-text">{s.value}</div>
              <div className="text-sm text-gray-500 mt-1">{s.label}</div>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section className="py-24 px-6">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="section-heading">Why AI Talent Match?</h2>
            <p className="text-gray-400 max-w-xl mx-auto">Powered by cutting-edge AI to transform how talent meets opportunity.</p>
          </div>
          <div className="grid md:grid-cols-2 gap-6">
            {features.map((f, i) => (
              <motion.div key={i} initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.1 }} viewport={{ once: true }} className="card glass-hover group">
                <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-brand-500/20 to-purple-500/20 flex items-center justify-center mb-4 group-hover:from-brand-500/30 group-hover:to-purple-500/30 transition-all">
                  <f.icon className="w-6 h-6 text-brand-400" />
                </div>
                <h3 className="text-lg font-semibold mb-2">{f.title}</h3>
                <p className="text-gray-400 text-sm leading-relaxed">{f.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-24 px-6">
        <div className="max-w-4xl mx-auto text-center card bg-gradient-to-br from-brand-900/50 to-purple-900/30 border-brand-500/20">
          <h2 className="text-3xl font-bold mb-4">Ready to find your match?</h2>
          <p className="text-gray-400 mb-8 max-w-lg mx-auto">Join thousands of candidates and recruiters using AI to transform hiring.</p>
          <Link to="/register" className="btn-primary text-lg px-8 py-4 rounded-2xl shadow-lg shadow-brand-600/25">Create Free Account</Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-6 border-t border-white/5">
        <div className="max-w-6xl mx-auto flex items-center justify-between text-sm text-gray-500">
          <span>© 2025 AI Talent Match. All rights reserved.</span>
          <div className="flex gap-6">
            <a href="#" className="hover:text-white transition-colors">Privacy</a>
            <a href="#" className="hover:text-white transition-colors">Terms</a>
            <a href="#" className="hover:text-white transition-colors">Contact</a>
          </div>
        </div>
      </footer>
    </div>
  );
}
