import React from 'react';
import { motion } from 'framer-motion';
import { UploadCloud, FileText, Mail } from 'lucide-react';

export default function LaserScannerIcon({ iconType = 'cloud' }) {
  const IconComponent = iconType === 'mail' ? Mail : iconType === 'file' ? FileText : UploadCloud;

  return (
    <div style={{ position: 'relative', width: '80px', height: '80px', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '16px' }}>
      {/* Base Icon */}
      <IconComponent size={64} color="var(--text-secondary)" strokeWidth={1} />
      
      {/* Laser Scanner Line */}
      <motion.div
        animate={{ top: ['0%', '100%', '0%'] }}
        transition={{ duration: 3, repeat: Infinity, ease: 'linear' }}
        style={{
          position: 'absolute',
          left: '-10%',
          right: '-10%',
          height: '2px',
          backgroundColor: 'var(--accent-pink)',
          boxShadow: '0 0 12px 3px rgba(168, 85, 247, 0.6)',
          zIndex: 10,
          borderRadius: '50%'
        }}
      />

      {/* Laser Scan Area Highlight */}
      <motion.div
        animate={{ top: ['0%', '100%', '0%'], height: ['0%', '40%', '0%'] }}
        transition={{ duration: 3, repeat: Infinity, ease: 'linear' }}
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          background: 'linear-gradient(to bottom, transparent, rgba(168, 85, 247, 0.1) 80%, var(--accent-pink))',
          zIndex: 5,
          opacity: 0.5,
          pointerEvents: 'none'
        }}
      />
    </div>
  );
}
