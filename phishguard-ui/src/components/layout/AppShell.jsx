import React from 'react';
import { Outlet, NavLink } from 'react-router-dom';
import { Shield } from 'lucide-react';
import DarkVeil from '../react-bits/DarkVeil';

export default function AppShell() {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', position: 'relative' }}>
      <div style={{ position: 'fixed', top: 0, left: 0, width: '100vw', height: '100vh', zIndex: -1 }}>
        <DarkVeil />
      </div>
      <header style={{
        height: '64px',
        display: 'flex',
        alignItems: 'center',
        padding: '0 32px',
        borderBottom: '1px solid var(--border-subtle)',
        backgroundColor: 'var(--bg-base)',
        position: 'relative',
        zIndex: 100
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginRight: '48px' }}>
          <Shield size={24} color="var(--accent-pink)" />
          <span style={{ fontWeight: 600, fontSize: '18px', letterSpacing: '-0.02em' }}>
            PhishGuard
          </span>
        </div>
        
        <nav style={{ display: 'flex', gap: '24px', fontSize: '14px', color: 'var(--text-secondary)' }}>
          <NavLink to="/" end className={({ isActive }) => isActive ? 'active-link' : ''}>Home</NavLink>
          <NavLink to="/url-scanner" className={({ isActive }) => isActive ? 'active-link' : ''}>URL Scanner</NavLink>
          <NavLink to="/bulk-scanner" className={({ isActive }) => isActive ? 'active-link' : ''}>Bulk Scanner</NavLink>
          <NavLink to="/email-scanner" className={({ isActive }) => isActive ? 'active-link' : ''}>Email Scanner</NavLink>
          <NavLink to="/model-status" className={({ isActive }) => isActive ? 'active-link' : ''}>ML Model Status</NavLink>
        </nav>

        <div style={{ flex: 1 }} />

        <button style={{
          padding: '8px 20px',
          borderRadius: '9999px',
          border: 'none',
          background: 'linear-gradient(90deg, var(--accent-pink), var(--accent-purple))',
          color: 'white',
          fontWeight: 600,
          fontSize: '14px',
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          boxShadow: '0 4px 14px rgba(168, 85, 247, 0.4)'
        }}>
          Get Started <span style={{ fontSize: '16px' }}>›</span>
        </button>
      </header>

      <main style={{ flex: 1, position: 'relative', display: 'flex', flexDirection: 'column' }}>
        <Outlet />
      </main>
      
      <style>{`
        nav a {
          text-decoration: none;
          color: var(--text-secondary);
          transition: color 0.2s;
        }
        nav a:hover {
          color: var(--text-primary);
        }
        nav a.active-link {
          color: var(--accent-pink);
          font-weight: 500;
        }
      `}</style>
    </div>
  );
}
