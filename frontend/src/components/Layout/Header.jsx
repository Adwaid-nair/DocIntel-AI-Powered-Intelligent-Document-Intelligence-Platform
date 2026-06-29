import React, { useContext } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { AuthContext } from '../../context/AuthContext';
import { Bell, Search, User, Menu } from 'lucide-react';

export default function Header({ setIsMobileMenuOpen }) {
  const { user } = useContext(AuthContext);
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const query = searchParams.get('q') || '';

  const handleSearch = (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const q = formData.get('search');
    navigate(`/?q=${encodeURIComponent(q)}`);
  };

  return (
    <header className="h-16 bg-white/80 dark:bg-slate-900/80 backdrop-blur-md border-b border-slate-200 dark:border-slate-800 flex items-center justify-between px-4 md:px-6 z-10 sticky top-0 transition-colors">
      <div className="flex-1 flex items-center gap-3">
        <button 
          onClick={() => setIsMobileMenuOpen(true)}
          className="md:hidden p-2 -ml-2 rounded-md text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
        >
          <Menu size={20} />
        </button>
        <form onSubmit={handleSearch} className="relative w-full max-w-md">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
            <Search size={18} />
          </div>
          <input
            name="search"
            type="text"
            defaultValue={query}
            placeholder="Search documents..."
            className="w-full pl-10 pr-4 py-2 bg-slate-100 dark:bg-slate-800 border-transparent rounded-full focus:bg-white dark:focus:bg-slate-900 focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 text-sm transition-all"
          />
        </form>
      </div>
      
      <div className="flex items-center space-x-4">
        <button className="p-2 rounded-full text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors">
          <Bell size={20} />
        </button>
        
        <div className="flex items-center space-x-3 border-l border-slate-200 dark:border-slate-700 pl-4">
          <div className="text-right hidden md:block">
            <p className="text-sm font-medium text-slate-700 dark:text-slate-200">
              {user?.email || 'User'}
            </p>
            <p className="text-xs text-slate-500 dark:text-slate-400">Standard Plan</p>
          </div>
          <div className="h-9 w-9 rounded-full bg-gradient-to-tr from-primary-500 to-cyan-500 flex items-center justify-center text-white shadow-md">
            <User size={18} />
          </div>
        </div>
      </div>
    </header>
  );
}
