import React, { useState } from 'react';
import { AlertCircle, CheckCircle, Info } from 'lucide-react';

export default function SymptomChecker() {
  const [formData, setFormData] = useState({
    GENDER: 0,
    AGE: 50,
    SMOKING: 0,
    ALCOHOL: 0,
    FAMILY_HISTORY: 0,
    FATIGUE: 0,
    WEIGHT_LOSS: 0,
    PERSISTENT_COUGH: 0,
    SHORTNESS_OF_BREATH: 0,
    CHEST_PAIN: 0,
    SKIN_LESION: 0,
    BREAST_LUMP: 0,
    NIPPLE_CHANGES: 0,
    BOWEL_CHANGES: 0,
    BLOOD_IN_STOOL: 0,
    URINATION_DIFFICULTY: 0,
    BLOOD_IN_URINE: 0
  });

  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const handleToggle = (e) => {
    const { name, checked } = e.target;
    setFormData(prev => ({ ...prev, [name]: checked ? 1 : 0 }));
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: parseInt(value) }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const res = await fetch('http://localhost:8000/predict-multi', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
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
    <div className="card" style={{ maxWidth: '900px', margin: '0 auto' }}>
      <h2 style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <AlertCircle className="text-secondary" /> Symptom Checker
      </h2>
      <p style={{ color: 'var(--text-muted)', marginBottom: '2rem' }}>
        Enter your demographics and any symptoms you are currently experiencing to receive an AI-driven risk estimate for 5 major cancers.
      </p>

      <form onSubmit={handleSubmit}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginBottom: '2rem' }}>
          <div>
            <div className="input-group">
              <label className="input-label">Age</label>
              <input type="number" name="AGE" value={formData.AGE} onChange={handleChange} className="input-field" min="1" max="120" />
            </div>
            <div className="input-group">
              <label className="input-label">Biological Sex</label>
              <select name="GENDER" value={formData.GENDER} onChange={handleChange} className="input-field">
                <option value="0">Female</option>
                <option value="1">Male</option>
              </select>
            </div>
          </div>
          <div className="checkbox-grid">
            <label className="checkbox-label">
              <input type="checkbox" name="SMOKING" checked={formData.SMOKING === 1} onChange={handleToggle} />
              Smoking History
            </label>
            <label className="checkbox-label">
              <input type="checkbox" name="ALCOHOL" checked={formData.ALCOHOL === 1} onChange={handleToggle} />
              Alcohol Consumption
            </label>
            <label className="checkbox-label">
              <input type="checkbox" name="FAMILY_HISTORY" checked={formData.FAMILY_HISTORY === 1} onChange={handleToggle} />
              Family Cancer History
            </label>
          </div>
        </div>

        <h3 style={{ marginBottom: '1rem' }}>Symptoms</h3>
        <div className="checkbox-grid" style={{ marginBottom: '2rem' }}>
            <label className="checkbox-label"><input type="checkbox" name="FATIGUE" checked={formData.FATIGUE === 1} onChange={handleToggle} /> Fatigue</label>
            <label className="checkbox-label"><input type="checkbox" name="WEIGHT_LOSS" checked={formData.WEIGHT_LOSS === 1} onChange={handleToggle} /> Unexplained Weight Loss</label>
            <label className="checkbox-label"><input type="checkbox" name="PERSISTENT_COUGH" checked={formData.PERSISTENT_COUGH === 1} onChange={handleToggle} /> Persistent Cough</label>
            <label className="checkbox-label"><input type="checkbox" name="SHORTNESS_OF_BREATH" checked={formData.SHORTNESS_OF_BREATH === 1} onChange={handleToggle} /> Shortness of Breath</label>
            <label className="checkbox-label"><input type="checkbox" name="CHEST_PAIN" checked={formData.CHEST_PAIN === 1} onChange={handleToggle} /> Chest Pain</label>
            <label className="checkbox-label"><input type="checkbox" name="SKIN_LESION" checked={formData.SKIN_LESION === 1} onChange={handleToggle} /> Skin Lesion / Mole Change</label>
            <label className="checkbox-label"><input type="checkbox" name="BREAST_LUMP" checked={formData.BREAST_LUMP === 1} onChange={handleToggle} /> Breast Lump</label>
            <label className="checkbox-label"><input type="checkbox" name="NIPPLE_CHANGES" checked={formData.NIPPLE_CHANGES === 1} onChange={handleToggle} /> Nipple Changes / Discharge</label>
            <label className="checkbox-label"><input type="checkbox" name="BOWEL_CHANGES" checked={formData.BOWEL_CHANGES === 1} onChange={handleToggle} /> Bowel Habit Changes</label>
            <label className="checkbox-label"><input type="checkbox" name="BLOOD_IN_STOOL" checked={formData.BLOOD_IN_STOOL === 1} onChange={handleToggle} /> Blood in Stool</label>
            <label className="checkbox-label"><input type="checkbox" name="URINATION_DIFFICULTY" checked={formData.URINATION_DIFFICULTY === 1} onChange={handleToggle} /> Difficulty Urinating</label>
            <label className="checkbox-label"><input type="checkbox" name="BLOOD_IN_URINE" checked={formData.BLOOD_IN_URINE === 1} onChange={handleToggle} /> Blood in Urine</label>
        </div>

        <button type="submit" className="btn btn-primary" style={{ width: '100%', fontSize: '1.1rem' }} disabled={loading}>
          {loading ? 'Analyzing...' : 'Generate Risk Report'}
        </button>
      </form>

      {error && <div style={{ color: 'var(--danger)', marginTop: '1rem', padding: '1rem', backgroundColor: 'var(--danger-light)', borderRadius: '8px' }}>Error: {error}</div>}

      {results && (
        <div style={{ marginTop: '3rem' }}>
          <h2 style={{ marginBottom: '1.5rem', textAlign: 'center' }}>Your Risk Report</h2>
          <div style={{ backgroundColor: 'var(--secondary-light)', padding: '1rem', borderRadius: '12px', marginBottom: '2rem', display: 'flex', gap: '0.5rem', alignItems: 'flex-start' }}>
            <Info size={20} className="text-secondary" style={{ flexShrink: 0, marginTop: '2px' }} />
            <p style={{ fontSize: '0.9rem', color: 'var(--secondary)', margin: 0 }}>{results.disclaimer}</p>
          </div>

          <div style={{ display: 'grid', gap: '1.5rem' }}>
            {results.predictions.map(pred => {
              const riskClass = pred.risk_label.includes("HIGH") ? "high-risk" : (pred.risk_label.includes("MODERATE") ? "moderate-risk" : "low-risk");
              const BadgeIcon = pred.risk_label.includes("HIGH") ? AlertCircle : CheckCircle;
              
              return (
                <div key={pred.target_id} className={`result-card ${riskClass}`}>
                  <div className="result-header">
                    <h3>{pred.cancer_name}</h3>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                      <span style={{ fontWeight: 600, fontSize: '1.1rem' }}>{(pred.risk_score * 100).toFixed(1)}%</span>
                      <span className={`badge badge-${riskClass.replace('-risk', '')}`}>
                        <BadgeIcon size={14} style={{ marginRight: '4px' }}/> {pred.risk_label}
                      </span>
                    </div>
                  </div>
                  
                  {pred.top_factors.length > 0 && (
                    <div className="shap-factors">
                      <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>Key Contributing Factors:</p>
                      {pred.top_factors.map(factor => (
                        <div key={factor.feature} className="shap-factor-row">
                          <span>{factor.label}</span>
                          <span className={factor.direction === 'increases' ? 'factor-increases' : 'factor-decreases'}>
                            {factor.direction === 'increases' ? '+' : ''}{factor.shap_value}
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
