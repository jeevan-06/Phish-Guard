import React, { useEffect, useState } from 'react';
import { motion, useSpring, useTransform } from 'framer-motion';

export default function CountUp({ to, duration = 2, delay = 0, className = '', style = {} }) {
  const [hasStarted, setHasStarted] = useState(false);
  const springValue = useSpring(0, {
    duration: duration * 1000,
    bounce: 0,
  });
  
  const displayValue = useTransform(springValue, (current) => Math.round(current));

  useEffect(() => {
    const timeout = setTimeout(() => {
      setHasStarted(true);
      springValue.set(to);
    }, delay * 1000);
    return () => clearTimeout(timeout);
  }, [to, delay, springValue]);

  return (
    <motion.span className={className} style={style}>
      {displayValue}
    </motion.span>
  );
}
