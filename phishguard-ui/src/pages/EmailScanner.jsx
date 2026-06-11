import React, { useState } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import Spotlight from '../components/ui/Spotlight';
import TerminalLoader from '../components/ui/TerminalLoader';
import DecryptedText from '../components/react-bits/DecryptedText';
import LaserScannerIcon from '../components/ui/LaserScannerIcon';
import CountUp from '../components/react-bits/CountUp';
import { Mail, Loader2, UploadCloud, AlertTriangle, CheckCircle, ShieldAlert, FileText, Link as LinkIcon } from 'lucide-react';

export default function EmailScanner() {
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
      const res = await axios.post('http://localhost:8000/api/scan/email', formData, {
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
      <h1 style={{ fontSize: '28px', fontWeight: 600, marginBottom: '8px' }}>Email Scanner</h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '32px' }}>Upload a .eml file to analyze metadata and extract malicious links.</p>

      {/* Upload Zone */}
      <div className="premium-card" style={{ marginBottom: '32px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '64px', borderStyle: 'dashed', cursor: 'pointer', position: 'relative' }}>
        <Spotlight />
        <input 
          type="file" 
          accept=".eml"
          onChange={(e) => setFile(e.target.files[0])}
          style={{ position: 'absolute', inset: 0, opacity: 0, cursor: 'pointer', zIndex: 5 }}
        />
        <LaserScannerIcon iconType="mail" />
        <h3 style={{ fontSize: '18px', fontWeight: 500, marginBottom: '8px' }}>
          {file ? file.name : 'Drag & Drop .eml file or click to browse'}
        </h3>
        <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>Supports .eml format only.</p>
        
        {file && (
          <motion.button 
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            onClick={(e) => { e.stopPropagation(); handleScan(); }}
            disabled={loading}
            style={{ marginTop: '24px', padding: '12px 32px', backgroundColor: 'var(--text-primary)', color: 'var(--bg-base)', border: 'none', borderRadius: '6px', fontWeight: 600, cursor: loading ? 'not-allowed' : 'pointer', display: 'flex', alignItems: 'center', gap: '8px', zIndex: 10 }}
          >
            {loading ? <Loader2 className="animate-spin" size={18} /> : <Mail size={18} />}
            {loading ? 'Scanning...' : 'SCAN EMAIL'}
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
            style={{ display: 'flex', gap: '24px', flexWrap: 'wrap' }}
          >
            {/* Left Column: Metadata & Risk Score */}
            <div style={{ flex: '1 1 400px', display: 'flex', flexDirection: 'column', gap: '24px' }}>
              
              <div className="premium-card">
                <Spotlight />
                <h3 style={{ fontSize: '12px', color: 'var(--text-secondary)', textTransform: 'uppercase', marginBottom: '24px' }}>Overall Risk</h3>
                <div style={{ display: 'flex', alignItems: 'center', gap: '24px' }}>
                  <div style={{ position: 'relative', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', width: '100px', height: '100px', borderRadius: '50%', border: `4px solid ${result.threatLevel === 'High' ? 'var(--status-dangerous)' : result.threatLevel === 'Medium' ? 'var(--status-suspicious)' : 'var(--status-safe)'}` }}>
                    <div className="mono" style={{ fontSize: '32px', fontWeight: 600, color: 'var(--text-primary)' }}>
                      <CountUp to={result.riskScore} />
                    </div>
                  </div>
                  <div style={{ flex: 1 }}>
                    <div style={{ fontSize: '24px', fontWeight: 600, color: result.threatLevel === 'High' ? 'var(--status-dangerous)' : result.threatLevel === 'Medium' ? 'var(--status-suspicious)' : 'var(--status-safe)' }}>
                      <DecryptedText text={result.threatLevel === 'High' ? 'DANGEROUS' : result.threatLevel === 'Medium' ? 'SUSPICIOUS' : 'SAFE'} />
                    </div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '14px', marginTop: '4px' }}>
                      Based on metadata and link analysis
                    </div>
                  </div>
                </div>
              </div>

              <div className="premium-card">
                <Spotlight />
                <h3 style={{ fontSize: '12px', color: 'var(--text-secondary)', textTransform: 'uppercase', marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <FileText size={16} /> Email Metadata
                </h3>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', fontSize: '14px' }}>
                  <div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '12px', marginBottom: '4px' }}>FROM</div>
                    <div className="mono" style={{ color: 'var(--text-primary)', wordBreak: 'break-all' }}>{result.from || 'Unknown'}</div>
                  </div>
                  <div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '12px', marginBottom: '4px' }}>TO</div>
                    <div className="mono" style={{ color: 'var(--text-primary)', wordBreak: 'break-all' }}>{result.to || 'Unknown'}</div>
                  </div>
                  <div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '12px', marginBottom: '4px' }}>SUBJECT</div>
                    <div style={{ color: 'var(--text-primary)', fontWeight: 500 }}>{result.subject || '(No Subject)'}</div>
                  </div>
                  <div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '12px', marginBottom: '4px' }}>DATE</div>
                    <div className="mono" style={{ color: 'var(--text-primary)' }}>{result.date || 'Unknown'}</div>
                  </div>
                </div>
              </div>
              
            </div>

            {/* Right Column: Suspicious Links */}
            <div className="premium-card" style={{ flex: '2 1 500px' }}>
              <Spotlight />
              <h3 style={{ fontSize: '12px', color: 'var(--text-secondary)', textTransform: 'uppercase', marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                <LinkIcon size={16} /> Suspicious Links Extracted ({result.detectedElements.suspiciousLinks})
              </h3>
              
              {result.detectedElements.links.length > 0 ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  {result.detectedElements.links.map((link, idx) => (
                    <motion.div 
                      key={idx}
                      initial={{ opacity: 0, x: 20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.2 + (idx * 0.1) }}
                      style={{ padding: '16px', backgroundColor: 'rgba(239, 68, 68, 0.05)', border: '1px solid rgba(239, 68, 68, 0.2)', borderRadius: '6px', display: 'flex', alignItems: 'flex-start', gap: '12px' }}
                    >
                      <AlertTriangle size={18} color="var(--status-dangerous)" style={{ flexShrink: 0, marginTop: '2px' }} />
                      <div className="mono" style={{ fontSize: '13px', color: 'var(--status-dangerous)', wordBreak: 'break-all' }}>
                        {link}
                      </div>
                    </motion.div>
                  ))}
                </div>
              ) : (
                <div style={{ color: 'var(--text-secondary)', fontStyle: 'italic', padding: '24px', textAlign: 'center', border: '1px dashed var(--border-subtle)', borderRadius: '6px' }}>
                  No suspicious links found in this email.
                </div>
              )}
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
