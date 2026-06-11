import React, { useEffect, useRef } from 'react';

export default function LaserFlow() {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    
    let width = canvas.width = window.innerWidth;
    let height = canvas.height = window.innerHeight;
    
    const lines = [];
    const numLines = 30;
    
    for (let i = 0; i < numLines; i++) {
      lines.push({
        y: Math.random() * height,
        speed: 0.5 + Math.random() * 2,
        length: 100 + Math.random() * 300,
        x: Math.random() * width,
        color: Math.random() > 0.5 ? 'rgba(236, 72, 153, 0.4)' : 'rgba(168, 85, 247, 0.4)',
        thickness: Math.random() * 2 + 1
      });
    }

    let animationFrameId;

    const render = () => {
      ctx.fillStyle = 'rgba(5, 5, 10, 0.2)'; // Fade effect for trails
      ctx.fillRect(0, 0, width, height);
      
      lines.forEach(line => {
        ctx.beginPath();
        ctx.moveTo(line.x, line.y);
        ctx.lineTo(line.x + line.length, line.y);
        ctx.strokeStyle = line.color;
        ctx.lineWidth = line.thickness;
        ctx.lineCap = 'round';
        ctx.shadowBlur = 10;
        ctx.shadowColor = line.color;
        ctx.stroke();
        
        line.x += line.speed;
        if (line.x > width) {
          line.x = -line.length;
          line.y = Math.random() * height;
        }
      });
      
      animationFrameId = requestAnimationFrame(render);
    };
    render();

    const handleResize = () => {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    };
    window.addEventListener('resize', handleResize);

    return () => {
      cancelAnimationFrame(animationFrameId);
      window.removeEventListener('resize', handleResize);
    };
  }, []);

  return (
    <canvas 
      ref={canvasRef} 
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width: '100%',
        height: '100%',
        zIndex: 0,
        pointerEvents: 'none',
        opacity: 0.8
      }}
    />
  );
}
