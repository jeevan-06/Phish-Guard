import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { motion } from 'framer-motion';
import { Activity, Cpu, CheckCircle } from 'lucide-react';
import Spotlight from '../components/ui/Spotlight';
import Skeleton from '../components/ui/Skeleton';
import LiveThreatFeed from '../components/ui/LiveThreatFeed';

export default function ModelStatus() {
  const [loading, setLoading] = useState(true);
  const [models, setModels] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchModels = async () => {
      try {
        const res = await axios.get('http://localhost:8000/api/stats/models');
        setModels(res.data.models);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    fetchModels();
  }, []);

  return (
    <div style={{ flex: 1, padding: '40px', maxWidth: '1200px', margin: '0 auto', width: '100%' }}>
      <h1 style={{ fontSize: '28px', fontWeight: 600, marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '12px' }}>
        <Activity color="var(--accent-pink)" /> AI Model Health
      </h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '32px' }}>Live performance metrics of deployed phishing detection models.</p>

      {error && <div style={{ color: 'var(--status-dangerous)', padding: '16px', border: '1px solid var(--status-dangerous)', borderRadius: '8px', marginBottom: '32px' }}>{error}</div>}

      <div style={{ display: 'flex', gap: '32px', flexWrap: 'wrap' }}>
        {/* Left Side: Model Metrics */}
        <div style={{ flex: '2 1 600px', display: 'flex', flexDirection: 'column', gap: '32px' }}>
          {loading ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
              {[1, 2].map(i => (
            <div key={i} className="premium-card" style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '16px' }}>
                <Skeleton width="150px" height="24px" />
                <Skeleton width="80px" height="24px" borderRadius="16px" />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '24px' }}>
                <Skeleton width="100%" height="20px" />
                <Skeleton width="100%" height="20px" />
                <Skeleton width="100%" height="20px" />
                <Skeleton width="100%" height="20px" />
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
          {models.map((model, idx) => (
            <motion.div 
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.1 }}
              key={idx} 
              className="premium-card" 
              style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}
            >
              <Spotlight />
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '16px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <Cpu color="var(--text-secondary)" />
                  <h2 style={{ fontSize: '18px', fontWeight: 600 }}>{model.name}</h2>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--status-safe)', fontSize: '14px', fontWeight: 500, padding: '4px 12px', backgroundColor: 'rgba(16, 185, 129, 0.1)', borderRadius: '16px' }}>
                  <CheckCircle size={16} /> {model.status}
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '24px' }}>
                <MetricBar label="Accuracy" value={model.accuracy} />
                <MetricBar label="Precision" value={model.precision} />
                <MetricBar label="Recall" value={model.recall} />
                <MetricBar label="F1 Score" value={model.f1} />
              </div>
            </motion.div>
          ))}
          {models.length === 0 && (
            <div style={{ color: 'var(--text-secondary)', fontStyle: 'italic', padding: '32px', textAlign: 'center', border: '1px dashed var(--border-subtle)', borderRadius: '8px' }}>
              No model data available.
            </div>
          )}
        </div>
      )}
        </div>

        {/* Right Side: Live Threat Feed */}
        <div style={{ flex: '1 1 300px', height: '600px' }}>
          <LiveThreatFeed />
        </div>
      </div>
    </div>
  );
}

function MetricBar({ label, value }) {
  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
        <span style={{ fontSize: '12px', color: 'var(--text-secondary)', textTransform: 'uppercase' }}>{label}</span>
        <span className="mono" style={{ fontSize: '14px', fontWeight: 500, color: 'var(--text-primary)' }}>{value.toFixed(1)}%</span>
      </div>
      <div style={{ height: '6px', backgroundColor: 'var(--bg-base)', borderRadius: '3px', overflow: 'hidden' }}>
        <motion.div 
          initial={{ width: 0 }}
          animate={{ width: `${value}%` }}
          transition={{ duration: 1, delay: 0.2 }}
          style={{ height: '100%', background: 'linear-gradient(90deg, var(--accent-pink), var(--accent-purple))' }}
        />
      </div>
    </div>
  );
}
