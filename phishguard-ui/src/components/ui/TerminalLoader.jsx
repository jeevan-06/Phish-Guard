import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

const LOGS = [
  "Initializing scan sequence...",
  "Resolving DNS records...",
  "Analyzing IP reputation...",
  "Extracting URL features...",
  "Calculating TF-IDF scores...",
  "Loading Random Forest model...",
  "Computing SHAP values...",
  "Evaluating heuristic rules...",
  "Cross-referencing global threat intel...",
  "Finalizing threat verdict..."
];

export default function TerminalLoader() {
  const [lines, setLines] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);

  useEffect(() => {
    if (currentIndex >= LOGS.length) return;

    // Random delay between 50ms and 200ms to simulate real terminal output
    const delay = Math.random() * 150 + 50;
    
    const timer = setTimeout(() => {
      setLines(prev => [...prev, LOGS[currentIndex]]);
      setCurrentIndex(prev => prev + 1);
    }, delay);

    return () => clearTimeout(timer);
  }, [currentIndex]);

  return (
    <div style={{
      width: '100%',
      backgroundColor: '#050505',
      border: '1px solid var(--border-subtle)',
      borderRadius: '8px',
      padding: '16px',
      fontFamily: 'monospace',
      fontSize: '12px',
      color: 'var(--status-safe)',
      overflow: 'hidden',
      position: 'relative',
      height: '140px',
      display: 'flex',
      flexDirection: 'column',
      justifyContent: 'flex-end'
    }}>
      <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: '24px', backgroundColor: '#111', borderBottom: '1px solid var(--border-subtle)', display: 'flex', alignItems: 'center', padding: '0 12px', gap: '6px' }}>
        <div style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#ef4444' }} />
        <div style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#eab308' }} />
        <div style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#22c55e' }} />
        <span style={{ marginLeft: '8px', color: '#666', fontSize: '10px' }}>phishguard_terminal</span>
      </div>
      
      <div style={{ marginTop: '24px', display: 'flex', flexDirection: 'column', gap: '4px' }}>
        {lines.slice(-4).map((line, idx) => (
          <motion.div
            key={idx}
            initial={{ opacity: 0, x: -5 }}
            animate={{ opacity: 1, x: 0 }}
            style={{ display: 'flex', gap: '8px' }}
          >
            <span style={{ color: '#666' }}>&gt;</span>
            <span>{line}</span>
          </motion.div>
        ))}
        {currentIndex < LOGS.length && (
          <motion.div
            animate={{ opacity: [1, 0, 1] }}
            transition={{ repeat: Infinity, duration: 0.8 }}
            style={{ display: 'flex', gap: '8px' }}
          >
            <span style={{ color: '#666' }}>&gt;</span>
            <span style={{ width: '8px', height: '14px', backgroundColor: 'var(--status-safe)', display: 'inline-block' }} />
          </motion.div>
        )}
      </div>
    </div>
  );
}
