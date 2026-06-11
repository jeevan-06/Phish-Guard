import React, { useState } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import Spotlight from '../components/ui/Spotlight';
import TerminalLoader from '../components/ui/TerminalLoader';
import LaserScannerIcon from '../components/ui/LaserScannerIcon';
import CountUp from '../components/react-bits/CountUp';
import { Layers, Loader2, UploadCloud, AlertTriangle, CheckCircle, ShieldAlert } from 'lucide-react';

export default function BulkScanner() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [file, setFile] = useState(null);

  const handleScan = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await axios.post('http://localhost:8000/api/scan/bulk', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ flex: 1, padding: '40px', maxWidth: '1200px', margin: '0 auto', width: '100%' }}>
      <h1 style={{ fontSize: '28px', fontWeight: 600, marginBottom: '8px' }}>Bulk Scanner</h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '32px' }}>Upload a .txt or .csv file to scan up to 1000 URLs at once.</p>

      {/* Upload Zone */}
      <div className="premium-card" style={{ marginBottom: '32px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '64px', borderStyle: 'dashed', cursor: 'pointer', position: 'relative' }}>
          <Spotlight />
        <input 
          type="file" 
          accept=".csv,.txt"
          onChange={(e) => setFile(e.target.files[0])}
          style={{ position: 'absolute', inset: 0, opacity: 0, cursor: 'pointer', zIndex: 5 }}
        />
        <LaserScannerIcon iconType="cloud" />
        <h3 style={{ fontSize: '18px', fontWeight: 500, marginBottom: '8px' }}>
          {file ? file.name : 'Drag & Drop file or click to browse'}
        </h3>
        <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>Supports .csv and .txt. Max 1000 URLs.</p>
        
        {file && (
          <motion.button 
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            onClick={(e) => { e.stopPropagation(); handleScan(); }}
            disabled={loading}
            style={{ marginTop: '24px', padding: '12px 32px', backgroundColor: 'var(--text-primary)', color: 'var(--bg-base)', border: 'none', borderRadius: '6px', fontWeight: 600, cursor: loading ? 'not-allowed' : 'pointer', display: 'flex', alignItems: 'center', gap: '8px', zIndex: 10 }}
          >
            {loading ? <Loader2 className="animate-spin" size={18} /> : <Layers size={18} />}
            {loading ? 'Scanning...' : 'SCAN FILE'}
          </motion.button>
        )}
      </div>

      {loading && (
        <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }} style={{ marginBottom: '32px' }}>
          <TerminalLoader />
        </motion.div>
      )}

      {error && <div style={{ color: 'var(--status-dangerous)', padding: '16px', border: '1px solid var(--status-dangerous)', borderRadius: '8px', marginBottom: '32px' }}>{error}</div>}

      <AnimatePresence>
        {result && !loading && (
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            {/* Summary Cards */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '24px', marginBottom: '32px' }}>
              <SummaryCard title="SAFE" count={result.safe} color="var(--status-safe)" icon={<CheckCircle size={24} color="var(--status-safe)" />} />
              <SummaryCard title="SUSPICIOUS" count={result.suspicious} color="var(--status-suspicious)" icon={<AlertTriangle size={24} color="var(--status-suspicious)" />} />
              <SummaryCard title="DANGEROUS" count={result.dangerous} color="var(--status-dangerous)" icon={<ShieldAlert size={24} color="var(--status-dangerous)" />} />
            </div>

            {/* Results Table */}
            <div className="premium-card" style={{ padding: 0, overflow: 'hidden' }}>
              <Spotlight />
              <div style={{ padding: '24px', borderBottom: '1px solid var(--border-subtle)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h3 style={{ fontSize: '14px', textTransform: 'uppercase', color: 'var(--text-secondary)' }}>Scan Results ({result.total})</h3>
              </div>
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '14px' }}>
                  <thead>
                    <tr style={{ backgroundColor: 'var(--bg-base)', color: 'var(--text-muted)' }}>
                      <th style={{ padding: '16px 24px', fontWeight: 500 }}>URL</th>
                      <th style={{ padding: '16px 24px', fontWeight: 500 }}>STATUS</th>
                      <th style={{ padding: '16px 24px', fontWeight: 500 }}>THREAT LEVEL</th>
                      <th style={{ padding: '16px 24px', fontWeight: 500 }}>CONFIDENCE</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.results.map((row, idx) => (
                      <motion.tr 
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: idx * 0.05 }}
                        key={idx} 
                        style={{ borderBottom: '1px solid var(--border-subtle)' }}
                      >
                        <td className="mono" style={{ padding: '16px 24px', color: 'var(--text-primary)', maxWidth: '400px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{row.url}</td>
                        <td style={{ padding: '16px 24px', color: row.status === 'Dangerous' ? 'var(--status-dangerous)' : 'var(--status-safe)' }}>{row.status}</td>
                        <td style={{ padding: '16px 24px' }}>
                          <span style={{ padding: '4px 8px', borderRadius: '4px', fontSize: '12px', backgroundColor: row.threatLevel === 'High' ? 'rgba(239,68,68,0.1)' : row.threatLevel === 'Medium' ? 'rgba(245,158,11,0.1)' : 'rgba(16,185,129,0.1)', color: row.threatLevel === 'High' ? 'var(--status-dangerous)' : row.threatLevel === 'Medium' ? 'var(--status-suspicious)' : 'var(--status-safe)' }}>
                            {row.threatLevel}
                          </span>
                        </td>
                        <td className="mono" style={{ padding: '16px 24px', color: 'var(--text-secondary)' }}>{row.confidence.toFixed(1)}%</td>
                      </motion.tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <style>{`
        .animate-spin { animation: spin 1s linear infinite; }
        @keyframes spin { 100% { transform: rotate(360deg); } }
      `}</style>
    </div>
  );
}

function SummaryCard({ title, count, color, icon }) {
  return (
    <div className="premium-card" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderLeft: `4px solid ${color}` }}>
      <Spotlight />
      <div>
        <div style={{ fontSize: '12px', textTransform: 'uppercase', color: 'var(--text-secondary)', marginBottom: '8px' }}>{title}</div>
        <div className="mono" style={{ fontSize: '36px', fontWeight: 600, color: 'var(--text-primary)' }}>
          <CountUp to={count} />
        </div>
      </div>
      <div>{icon}</div>
    </div>
  );
}
