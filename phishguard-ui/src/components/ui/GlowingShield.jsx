import React from 'react';
import { motion } from 'framer-motion';

export default function GlowingShield() {
  return (
    <div style={{ position: 'relative', width: '300px', height: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '40px auto' }}>
      
      {/* Glowing Ambient Background */}
      <div style={{
        position: 'absolute',
        width: '100%',
        height: '100%',
        background: 'radial-gradient(circle, rgba(255, 79, 216, 0.15) 0%, rgba(168, 85, 247, 0) 70%)',
        zIndex: 0
      }} />

      {/* Energy Rings (Floor Hologram) */}
      <motion.div
        animate={{ scale: [1, 1.1, 1], opacity: [0.4, 0.8, 0.4] }}
        transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut' }}
        style={{
          position: 'absolute',
          bottom: '10px',
          width: '280px',
          height: '280px',
          borderRadius: '50%',
          border: '2px solid rgba(255, 79, 216, 0.6)',
          transform: 'scaleY(0.15)',
          boxShadow: '0 0 30px rgba(255, 79, 216, 0.8), inset 0 0 20px rgba(255, 79, 216, 0.5)',
          zIndex: 1
        }}
      />
      <motion.div
        animate={{ scale: [1.1, 1, 1.1], opacity: [0.8, 0.4, 0.8] }}
        transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut' }}
        style={{
          position: 'absolute',
          bottom: '10px',
          width: '200px',
          height: '200px',
          borderRadius: '50%',
          border: '1px solid rgba(168, 85, 247, 0.8)',
          transform: 'scaleY(0.15)',
          boxShadow: '0 0 20px rgba(168, 85, 247, 0.8)',
          zIndex: 1
        }}
      />

      {/* Floating Shield */}
      <motion.div
        animate={{ y: [-15, 5, -15] }}
        transition={{ duration: 5, repeat: Infinity, ease: 'easeInOut' }}
        style={{
          position: 'relative',
          width: '140px',
          height: '160px',
          zIndex: 10,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          filter: 'drop-shadow(0 0 40px rgba(168, 85, 247, 0.8))'
        }}
      >
        <svg viewBox="0 0 100 120" style={{ position: 'absolute', width: '100%', height: '100%', zIndex: -1 }}>
          <defs>
            <linearGradient id="shieldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="rgba(255, 79, 216, 0.3)" />
              <stop offset="100%" stopColor="rgba(168, 85, 247, 0.05)" />
            </linearGradient>
            <linearGradient id="shieldBorder" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#ff4fd8" />
              <stop offset="100%" stopColor="#8b5cf6" />
            </linearGradient>
          </defs>
          <path 
            d="M50 5 L95 20 C95 60 75 95 50 115 C25 95 5 60 5 20 Z" 
            fill="url(#shieldGrad)" 
            stroke="url(#shieldBorder)" 
            strokeWidth="3"
            style={{ filter: 'drop-shadow(0 0 10px rgba(255, 79, 216, 0.5))' }}
          />
          {/* Inner accent line */}
          <path 
            d="M50 12 L87 25 C87 58 70 88 50 105 C30 88 13 58 13 25 Z" 
            fill="none" 
            stroke="rgba(255, 255, 255, 0.3)" 
            strokeWidth="1"
          />
        </svg>

        <span style={{
          fontSize: '72px',
          fontWeight: 900,
          background: 'linear-gradient(135deg, #ffffff 30%, #ff4fd8 100%)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          fontFamily: 'sans-serif',
          marginTop: '-10px'
        }}>
          P
        </span>
      </motion.div>
    </div>
  );
}
