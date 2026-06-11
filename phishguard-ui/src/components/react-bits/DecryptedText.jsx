import React, { useEffect, useState, useRef } from 'react';
import { motion } from 'framer-motion';

/**
 * DecryptedText Component
 * Scrambles text through random characters before revealing the final string.
 */
export default function DecryptedText({
  text,
  speed = 40,
  maxIterations = 10,
  characters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()_+-=[]{}|;:\'",.<>/?',
  className = '',
  style = {},
  animateOn = 'view' // 'view' or 'hover'
}) {
  const [displayText, setDisplayText] = useState(text);
  const [isScrambling, setIsScrambling] = useState(false);
  const isMounted = useRef(false);

  const scramble = () => {
    if (isScrambling) return;
    setIsScrambling(true);

    let iteration = 0;
    const length = text.length;
    
    const interval = setInterval(() => {
      setDisplayText((current) => {
        return text
          .split('')
          .map((char, index) => {
            if (index < iteration) {
              return text[index];
            }
            return characters[Math.floor(Math.random() * characters.length)];
          })
          .join('');
      });

      if (iteration >= length) {
        clearInterval(interval);
        setIsScrambling(false);
      }

      iteration += length / maxIterations;
    }, speed);
  };

  useEffect(() => {
    if (animateOn === 'view') {
      scramble();
    }
  }, [text, animateOn]);

  return (
    <motion.span
      className={className}
      style={style}
      onMouseEnter={animateOn === 'hover' ? scramble : undefined}
    >
      {displayText}
    </motion.span>
  );
}
