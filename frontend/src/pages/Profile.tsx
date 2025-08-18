import { useAuthStore } from '@/stores/authStore';
import { User, Mail, Shield, Calendar } from 'lucide-react';

export default function Profile() {
  const { user } = useAuthStore();
  return (
    <div className="max-w-3xl">
      <h1 className="text-3xl font-bold mb-8">My Profile</h1>
      <div className="card mb-6">
        <div className="flex items-center gap-6 mb-6">
          <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-brand-400 to-purple-500 flex items-center justify-center text-2xl font-bold">
            {user?.first_name?.[0]}{user?.last_name?.[0]}
          </div>
          <div>
            <h2 className="text-xl font-bold">{user?.first_name} {user?.last_name}</h2>
            <p className="text-gray-400 flex items-center gap-2 mt-1"><Mail className="w-4 h-4" />{user?.email}</p>
            <div className="flex items-center gap-3 mt-2">
              <span className="badge-brand capitalize"><Shield className="w-3 h-3 mr-1 inline" />{user?.role}</span>
              <span className={user?.is_verified ? 'badge-success' : 'badge-warning'}>{user?.is_verified ? 'Verified' : 'Unverified'}</span>
            </div>
          </div>
        </div>
      </div>
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Profile Settings</h3>
        <div className="grid grid-cols-2 gap-4">
          <div><label className="block text-sm text-gray-400 mb-1">First Name</label><input className="input" defaultValue={user?.first_name} /></div>
          <div><label className="block text-sm text-gray-400 mb-1">Last Name</label><input className="input" defaultValue={user?.last_name} /></div>
          <div className="col-span-2"><label className="block text-sm text-gray-400 mb-1">Email</label><input className="input" defaultValue={user?.email} disabled /></div>
        </div>
        <button className="btn-primary mt-6">Save Changes</button>
      </div>
    </div>
  );
}
