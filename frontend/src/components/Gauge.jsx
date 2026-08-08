import { useEffect, useState } from 'react'

export default function Gauge({ percentage, label }) {
  const [offset, setOffset] = useState(502) // 2 * PI * R (R=80) = 502
  const radius = 80
  const circumference = 2 * Math.PI * radius

  useEffect(() => {
    // Animate to the target percentage
    const targetOffset = circumference - (percentage / 100) * circumference
    
    // Slight delay for smooth entrance
    const timer = setTimeout(() => {
      setOffset(targetOffset)
    }, 100)

    return () => clearTimeout(timer)
  }, [percentage, circumference])

  const isHigh = percentage >= 60

  return (
    <div className="gauge-container">
      <div style={{ position: 'relative' }}>
        <svg className="gauge-svg" viewBox="0 0 200 200">
          <circle 
            className="gauge-bg"
            cx="100" cy="100" r={radius} 
          />
          <circle 
            className="gauge-fill"
            cx="100" cy="100" r={radius} 
            stroke={isHigh ? 'var(--danger)' : 'var(--success)'}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
          />
        </svg>
        <div className="gauge-text" style={{ 
          top: 0, left: 0, right: 0, bottom: 0 
        }}>
          <span className="gauge-value">{percentage.toFixed(1)}%</span>
        </div>
      </div>
      <div className={`gauge-label ${isHigh ? 'high' : 'low'}`}>
        {label}
      </div>
    </div>
  )
}
