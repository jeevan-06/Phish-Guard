import React, { useState } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import Spotlight from '../components/ui/Spotlight';
import TerminalLoader from '../components/ui/TerminalLoader';
import DecryptedText from '../components/react-bits/DecryptedText';
import CountUp from '../components/react-bits/CountUp';
import { Shield, ShieldAlert, CheckCircle, Loader2 } from 'lucide-react';

export default function UrlScanner() {
  const [url, setUrl] = useState('');
  const [vtKey, setVtKey] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleScan = async (e) => {
    e.preventDefault();
    if (!url) return;
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const payload = { url };
      if (vtKey) payload.vt_api_key = vtKey;
      const res = await axios.post('http://localhost:8000/api/scan/url', payload);
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ flex: 1, padding: '40px', maxWidth: '1200px', margin: '0 auto', width: '100%' }}>
      <h1 style={{ fontSize: '28px', fontWeight: 600, marginBottom: '8px' }}>URL Scanner</h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '32px' }}>Analyze any URL for phishing indicators using machine learning.</p>

      {/* Input Section */}
      <form onSubmit={handleScan} className="premium-card" style={{ marginBottom: '32px', display: 'flex', gap: '16px', flexWrap: 'wrap' }}>
        <Spotlight />
        <div style={{ flex: '1 1 400px' }}>
          <label style={{ display: 'block', fontSize: '12px', color: 'var(--text-secondary)', marginBottom: '8px', textTransform: 'uppercase' }}>Target URL</label>
          <input 
            type="url" 
            required
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="https://example.com"
            style={{ width: '100%', padding: '12px 16px', backgroundColor: 'var(--bg-base)', border: '1px solid var(--border-subtle)', borderRadius: '6px', color: 'var(--text-primary)', outline: 'none', transition: 'border-color 0.2s' }}
            onFocus={(e) => e.target.style.borderColor = 'var(--accent-pink)'}
            onBlur={(e) => e.target.style.borderColor = 'var(--border-subtle)'}
          />
        </div>
        <div style={{ flex: '0 1 250px' }}>
          <label style={{ display: 'block', fontSize: '12px', color: 'var(--text-secondary)', marginBottom: '8px', textTransform: 'uppercase' }}>VirusTotal API Key (Optional)</label>
          <input 
            type="password" 
            value={vtKey}
            onChange={(e) => setVtKey(e.target.value)}
            placeholder="Enter key..."
            style={{ width: '100%', padding: '12px 16px', backgroundColor: 'var(--bg-base)', border: '1px solid var(--border-subtle)', borderRadius: '6px', color: 'var(--text-primary)', outline: 'none', transition: 'border-color 0.2s' }}
            onFocus={(e) => e.target.style.borderColor = 'var(--accent-pink)'}
            onBlur={(e) => e.target.style.borderColor = 'var(--border-subtle)'}
          />
        </div>
        <div style={{ display: 'flex', alignItems: 'flex-end' }}>
          <motion.button 
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            type="submit"
            disabled={loading}
            style={{ padding: '12px 32px', backgroundColor: 'var(--text-primary)', color: 'var(--bg-base)', border: 'none', borderRadius: '6px', fontWeight: 600, cursor: loading ? 'not-allowed' : 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}
          >
            {loading ? <Loader2 className="animate-spin" size={18} /> : <Shield size={18} />}
            {loading ? 'Scanning...' : 'SCAN'}
          </motion.button>
        </div>
      </form>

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
            {/* Left: Verdict */}
            <div className="premium-card" style={{ flex: '1 1 300px' }}>
              <Spotlight />
              <h3 style={{ fontSize: '12px', color: 'var(--text-secondary)', textTransform: 'uppercase', marginBottom: '24px' }}>Threat Verdict</h3>
              
              <div style={{ textAlign: 'center', padding: '24px 0' }}>
                <div style={{ position: 'relative', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', width: '160px', height: '160px', borderRadius: '50%', border: `4px solid ${result.prediction === 'phishing' ? 'var(--status-dangerous)' : 'var(--status-safe)'}` }}>
                  {result.prediction === 'phishing' ? <ShieldAlert size={48} color="var(--status-dangerous)" style={{ position: 'absolute', top: '-24px', backgroundColor: 'var(--bg-surface)', padding: '0 8px' }} /> : <CheckCircle size={48} color="var(--status-safe)" style={{ position: 'absolute', top: '-24px', backgroundColor: 'var(--bg-surface)', padding: '0 8px' }} />}
                  <div style={{ display: 'flex', flexDirection: 'column' }}>
                    <div className="mono" style={{ fontSize: '48px', fontWeight: 600, color: 'var(--text-primary)' }}>
                      <CountUp to={Math.round(result.confidence * 100)} />
                    </div>
                    <span style={{ fontSize: '12px', color: 'var(--text-secondary)', textTransform: 'uppercase' }}>Confidence</span>
                  </div>
                </div>

                <div style={{ marginTop: '24px', fontSize: '24px', fontWeight: 600, color: result.prediction === 'phishing' ? 'var(--status-dangerous)' : 'var(--status-safe)' }}>
                  <DecryptedText text={result.prediction === 'phishing' ? 'HIGH RISK' : 'SAFE'} />
                </div>
              </div>
            </div>

            {/* Right: SHAP Features */}
            <div className="premium-card" style={{ flex: '2 1 500px' }}>
              <Spotlight />
              <h3 style={{ fontSize: '12px', color: 'var(--text-secondary)', textTransform: 'uppercase', marginBottom: '24px' }}>SHAP Feature Contributions</h3>
              
              <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                {result.top_features.map((feature, idx) => (
                  <div key={idx}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '14px', marginBottom: '8px' }}>
                      <span className="mono">{feature.feature}</span>
                      <span className="mono" style={{ color: feature.shap_value > 0 ? 'var(--status-dangerous)' : 'var(--status-safe)' }}>
                        {feature.shap_value > 0 ? '+' : ''}{(feature.shap_value * 100).toFixed(2)}
                      </span>
                    </div>
                    <div style={{ height: '4px', backgroundColor: 'var(--bg-base)', borderRadius: '2px', overflow: 'hidden' }}>
                      <motion.div 
                        initial={{ width: 0 }}
                        animate={{ width: `${Math.min(Math.abs(feature.shap_value * 100), 100)}%` }}
                        transition={{ delay: 0.5 + (idx * 0.1), duration: 0.8 }}
                        style={{ height: '100%', backgroundColor: feature.shap_value > 0 ? 'var(--status-dangerous)' : 'var(--status-safe)' }}
                      />
                    </div>
                  </div>
                ))}
                {result.top_features.length === 0 && (
                  <div style={{ color: 'var(--text-secondary)', fontStyle: 'italic' }}>No features extracted.</div>
                )}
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
