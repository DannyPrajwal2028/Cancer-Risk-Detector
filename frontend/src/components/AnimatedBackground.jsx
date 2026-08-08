import React, { useEffect, useState } from 'react';

export default function AnimatedBackground() {
  const [particles, setParticles] = useState([]);

  useEffect(() => {
    // Generate 30 random particles
    const newParticles = Array.from({ length: 30 }).map((_, i) => ({
      id: i,
      left: `${Math.random() * 100}%`,
      animationDuration: `${Math.random() * 20 + 15}s`,
      animationDelay: `${Math.random() * -30}s`,
      opacity: Math.random() * 0.2 + 0.05,
      size: `${Math.random() * 40 + 10}px`,
      type: Math.random() > 0.5 ? 'plus' : 'circle', // Half medical crosses, half circles
    }));
    setParticles(newParticles);
  }, []);

  return (
    <div className="animated-background">
      {particles.map(p => (
        <div 
          key={p.id} 
          className={`particle ${p.type}`}
          style={{
            left: p.left,
            animationDuration: p.animationDuration,
            animationDelay: p.animationDelay,
            opacity: p.opacity,
            width: p.size,
            height: p.size,
          }}
        >
          {p.type === 'plus' ? '+' : ''}
        </div>
      ))}
    </div>
  );
}
