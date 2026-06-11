import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ShieldAlert, Crosshair, AlertTriangle } from 'lucide-react';

const THREATS = [
  { type: 'Phishing', ip: '194.22.x.x', target: 'login-portal', risk: 'HIGH' },
  { type: 'Malware Drop', ip: '45.14.x.x', target: 'invoice.eml', risk: 'CRITICAL' },
  { type: 'Credential Theft', ip: '89.110.x.x', target: 'auth-redirect', risk: 'HIGH' },
  { type: 'Suspicious Link', ip: '172.67.x.x', target: 'bit.ly/...', risk: 'MEDIUM' },
  { type: 'Zero-Day', ip: '104.21.x.x', target: 'banking-app', risk: 'CRITICAL' },
  { type: 'Spam Relay', ip: '185.199.x.x', target: 'bulk-mail', risk: 'LOW' }
];

export default function LiveThreatFeed() {
  const [feed, setFeed] = useState([]);

  useEffect(() => {
    const addThreat = () => {
      const newThreat = THREATS[Math.floor(Math.random() * THREATS.length)];
      setFeed(prev => [
        { ...newThreat, id: Date.now(), time: new Date().toLocaleTimeString('en-US', { hour12: false }) },
        ...prev
      ].slice(0, 5)); // Keep last 5
    };

    // Initial population
    addThreat();
    addThreat();

    const interval = setInterval(() => {
      addThreat();
    }, 4000); // New threat every 4 seconds

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="premium-card" style={{ height: '100%', overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingBottom: '16px', borderBottom: '1px solid var(--border-subtle)', marginBottom: '16px' }}>
        <h3 style={{ fontSize: '12px', color: 'var(--text-secondary)', textTransform: 'uppercase', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Crosshair size={14} /> Live Global Feed
        </h3>
        <span style={{ width: '8px', height: '8px', backgroundColor: 'var(--status-dangerous)', borderRadius: '50%', boxShadow: '0 0 8px var(--status-dangerous)' }}>
          <motion.div
            animate={{ opacity: [1, 0, 1] }}
            transition={{ duration: 1.5, repeat: Infinity }}
            style={{ width: '100%', height: '100%', backgroundColor: 'inherit', borderRadius: 'inherit' }}
          />
        </span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', flex: 1, overflow: 'hidden' }}>
        <AnimatePresence>
          {feed.map((item) => (
            <motion.div
              key={item.id}
              initial={{ opacity: 0, x: 20, height: 0 }}
              animate={{ opacity: 1, x: 0, height: 'auto' }}
              exit={{ opacity: 0, scale: 0.95 }}
              transition={{ duration: 0.3 }}
              style={{ fontSize: '12px', display: 'flex', flexDirection: 'column', gap: '4px', padding: '12px', backgroundColor: 'var(--bg-base)', borderRadius: '6px', borderLeft: `2px solid ${item.risk === 'CRITICAL' || item.risk === 'HIGH' ? 'var(--status-dangerous)' : item.risk === 'MEDIUM' ? 'var(--status-suspicious)' : 'var(--status-safe)'}` }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-secondary)' }}>
                <span className="mono">[{item.time}]</span>
                <span style={{ fontSize: '10px', color: item.risk === 'CRITICAL' || item.risk === 'HIGH' ? 'var(--status-dangerous)' : 'var(--text-secondary)', fontWeight: item.risk === 'CRITICAL' ? 700 : 400 }}>{item.risk} RISK</span>
              </div>
              <div style={{ color: 'var(--text-primary)' }}>
                <span style={{ fontWeight: 600 }}>{item.type}</span> blocked from <span className="mono" style={{ color: 'var(--accent-pink)' }}>{item.ip}</span>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </div>
  );
}
