import React, { useState } from 'react';
import { Leaf, AlertTriangle, ShieldCheck, Plus, X } from 'lucide-react';

export default function ChemicalAnalyzer() {
  const [inputValue, setInputValue] = useState('');
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const handleAddItem = (e) => {
    e.preventDefault();
    if (inputValue.trim() && !items.includes(inputValue.trim())) {
      setItems([...items, inputValue.trim()]);
      setInputValue('');
    }
  };

  const removeItem = (index) => {
    setItems(items.filter((_, i) => i !== index));
  };

  const handleSubmit = async () => {
    if (items.length === 0) return;
    setLoading(true);
    setError(null);
    try {
      const res = await fetch('http://localhost:8000/check-diet', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ foods: items })
      });
      if (!res.ok) throw new Error('API Request failed');
      const data = await res.json();
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card" style={{ maxWidth: '800px', margin: '0 auto' }}>
      <h2 style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <Leaf className="text-primary" /> Diet & Skincare Chemical Analyzer
      </h2>
      <p style={{ color: 'var(--text-muted)', marginBottom: '2rem' }}>
        Enter foods, food additives, or skincare ingredients to check them against the IARC carcinogen and endocrine disruptor database.
      </p>

      <form onSubmit={handleAddItem} style={{ display: 'flex', gap: '1rem', marginBottom: '1.5rem' }}>
        <input 
          type="text" 
          value={inputValue} 
          onChange={(e) => setInputValue(e.target.value)} 
          className="input-field" 
          style={{ flex: 1 }}
          placeholder="e.g., Bacon, Sodium Nitrite, Talcum powder, Paraben..." 
        />
        <button type="submit" className="btn btn-secondary">
          <Plus size={20} /> Add
        </button>
      </form>

      {items.length > 0 && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '2rem' }}>
          {items.map((item, idx) => (
            <span key={idx} className="badge badge-info" style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', padding: '0.5rem 1rem' }}>
              {item}
              <X size={14} style={{ cursor: 'pointer' }} onClick={() => removeItem(idx)} />
            </span>
          ))}
        </div>
      )}

      <button onClick={handleSubmit} className="btn btn-primary" style={{ width: '100%', fontSize: '1.1rem' }} disabled={loading || items.length === 0}>
        {loading ? 'Analyzing...' : 'Analyze Items'}
      </button>

      {error && <div style={{ color: 'var(--danger)', marginTop: '1rem' }}>Error: {error}</div>}

      {results && (
        <div style={{ marginTop: '3rem', paddingTop: '2rem', borderTop: '1px solid var(--border)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
            <h3 style={{ margin: 0 }}>Analysis Summary</h3>
            {results.summary.overall_risk_level.includes("HIGH") ? (
              <span className="badge badge-high" style={{ fontSize: '1rem', padding: '0.5rem 1rem' }}><AlertTriangle size={18} style={{ marginRight: '0.5rem'}}/> {results.summary.overall_risk_level}</span>
            ) : results.summary.overall_risk_level.includes("MODERATE") ? (
              <span className="badge badge-moderate" style={{ fontSize: '1rem', padding: '0.5rem 1rem' }}><AlertTriangle size={18} style={{ marginRight: '0.5rem'}}/> {results.summary.overall_risk_level}</span>
            ) : results.summary.overall_risk_level.includes("NO KNOWN") ? (
              <span className="badge badge-low" style={{ fontSize: '1rem', padding: '0.5rem 1rem' }}><ShieldCheck size={18} style={{ marginRight: '0.5rem'}}/> {results.summary.overall_risk_level}</span>
            ) : (
              <span className="badge badge-moderate" style={{ fontSize: '1rem', padding: '0.5rem 1rem' }}><AlertTriangle size={18} style={{ marginRight: '0.5rem'}}/> {results.summary.overall_risk_level}</span>
            )}
          </div>

          <div className="grid-3" style={{ marginBottom: '2rem' }}>
            <div className="card" style={{ padding: '1.5rem', textAlign: 'center' }}>
              <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--danger)' }}>{results.summary.group1_count}</div>
              <div style={{ color: 'var(--text-muted)' }}>Group 1 Carcinogens</div>
            </div>
            <div className="card" style={{ padding: '1.5rem', textAlign: 'center' }}>
              <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--warning)' }}>{results.summary.group2a_count + results.summary.group2b_count}</div>
              <div style={{ color: 'var(--text-muted)' }}>Group 2A/2B Carcinogens</div>
            </div>
            <div className="card" style={{ padding: '1.5rem', textAlign: 'center' }}>
              <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--secondary)' }}>{results.summary.other_hazards_count}</div>
              <div style={{ color: 'var(--text-muted)' }}>Endocrine Disruptors</div>
            </div>
          </div>

          <h3 style={{ marginBottom: '1rem' }}>Flagged Items ({results.flagged_items.length})</h3>
          {results.flagged_items.length === 0 ? (
            <p style={{ color: 'var(--success)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <ShieldCheck size={20} /> Great job! None of your items were flagged in our database.
            </p>
          ) : (
            <div style={{ display: 'grid', gap: '1rem' }}>
              {results.flagged_items.map((flag, idx) => (
                <div key={idx} style={{ backgroundColor: 'var(--surface)', border: '1px solid var(--border)', borderRadius: '12px', padding: '1rem 1.5rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                    <h4 style={{ margin: 0, color: 'var(--danger)' }}>{flag.user_input} <span style={{ color: 'var(--text-muted)', fontSize: '0.9rem', fontWeight: 400 }}>matches</span> {flag.matched_hazard}</h4>
                    <span className="badge badge-high">IARC: {flag.iarc_group}</span>
                  </div>
                  <p style={{ fontSize: '0.9rem', color: 'var(--text-main)', marginBottom: '0.25rem' }}><strong>Category:</strong> {flag.category}</p>
                  <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)', margin: 0 }}>{flag.flag_reason}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
