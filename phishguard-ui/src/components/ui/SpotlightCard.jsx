import React, { useRef, useState } from 'react';

export default function SpotlightCard({ 
  children, 
  className = '', 
  style = {}, 
  spotlightColor = 'rgba(168, 85, 247, 0.12)', 
  onClick, 
  as: Component = 'div', 
  ...props 
}) {
  const divRef = useRef(null);
  const [isFocused, setIsFocused] = useState(false);
  const [position, setPosition] = useState({ x: 0, y: 0 });
  const [opacity, setOpacity] = useState(0);

  const handleMouseMove = (e) => {
    if (!divRef.current || isFocused) return;
    const rect = divRef.current.getBoundingClientRect();
    setPosition({ x: e.clientX - rect.left, y: e.clientY - rect.top });
  };

  const handleFocus = () => {
    setIsFocused(true);
    setOpacity(1);
  };

  const handleBlur = () => {
    setIsFocused(false);
    setOpacity(0);
  };

  const handleMouseEnter = () => {
    setOpacity(1);
  };

  const handleMouseLeave = () => {
    setOpacity(0);
  };

  return (
    <Component
      ref={divRef}
      onMouseMove={handleMouseMove}
      onFocus={handleFocus}
      onBlur={handleBlur}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      onClick={onClick}
      className={`premium-card ${className}`}
      style={{
        ...style,
        position: style.position || 'relative',
        overflow: 'hidden'
      }}
      {...props}
    >
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          pointerEvents: 'none',
          opacity,
          transition: 'opacity 0.3s ease',
          background: `radial-gradient(800px circle at ${position.x}px ${position.y}px, ${spotlightColor}, transparent 40%)`,
          zIndex: 0
        }}
      />
      {/* 
        Ensure children sit above the absolute background.
        If children elements don't have position relative, they might sit behind it.
      */}
      <div style={{ position: 'relative', zIndex: 1, height: '100%', width: '100%', display: style.display || 'block', flexDirection: style.flexDirection, gap: style.gap, alignItems: style.alignItems, justifyContent: style.justifyContent, flexWrap: style.flexWrap }}>
        {children}
      </div>
    </Component>
  );
}
