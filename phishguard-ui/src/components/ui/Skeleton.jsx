import React from 'react';
import { motion } from 'framer-motion';

export default function Skeleton({ width = '100%', height = '20px', borderRadius = '4px', style = {}, className = '' }) {
  return (
    <motion.div
      className={className}
      animate={{ opacity: [0.1, 0.3, 0.1] }}
      transition={{ duration: 1.5, repeat: Infinity, ease: 'easeInOut' }}
      style={{
        width,
        height,
        borderRadius,
        backgroundColor: 'var(--text-secondary)',
        ...style
      }}
    />
  );
}
