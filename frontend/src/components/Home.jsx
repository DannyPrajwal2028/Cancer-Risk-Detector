import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ShieldCheck, Stethoscope, Leaf, ArrowRight, Activity, ChevronLeft, ChevronRight, X, Heart, Droplets, Dumbbell } from 'lucide-react';

const myths = [
  {
    myth: "Antiperspirants cause breast cancer.",
    fact: "The American Cancer Society states there is no strong epidemiological link between deodorants and breast cancer."
  },
  {
    myth: "Microwaving food in plastic containers causes cancer.",
    fact: "Only if the plastic isn't 'microwave-safe.' Always check the label to ensure chemicals won't leach!"
  },
  {
    myth: "Eating sugar makes cancer grow faster.",
    fact: "All cells use sugar. While limiting sugar is healthy, eating it doesn't specifically speed up cancer cell growth."
  }
];

export default function Home() {
  const navigate = useNavigate();
  const [currentMyth, setCurrentMyth] = useState(0);
  const [activeModal, setActiveModal] = useState(null); // 'lifestyle', 'diet', 'env'

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentMyth((prev) => (prev + 1) % myths.length);
    }, 6000);
    return () => clearInterval(timer);
  }, []);

  const nextMyth = () => setCurrentMyth((prev) => (prev + 1) % myths.length);
  const prevMyth = () => setCurrentMyth((prev) => (prev - 1 + myths.length) % myths.length);

  return (
    <div>
      {/* 4. Privacy First Banner */}
      <div className="trust-banner">
        <ShieldCheck size={24} className="text-secondary flex-shrink-0" />
        <p>
          <strong>Your Privacy Matters:</strong> Your data is analyzed instantly on your device and is never stored, sold, or shared. 
          This tool is for educational purposes and does not replace professional medical advice.
        </p>
      </div>

      {/* 5. Interactive Hero Section */}
      <section className="hero">
        <h1>Take Control of Your Health Today.</h1>
        <p>Explore how your daily habits, diet, and skincare routines impact your long-term health.</p>
        <div className="hero-actions">
          <button onClick={() => navigate('/symptoms')} className="btn btn-primary" style={{ fontSize: '1.1rem', padding: '1rem 2rem' }}>
            <Stethoscope size={20} /> Check My Symptoms <ArrowRight size={18} />
          </button>
          <button onClick={() => navigate('/chemicals')} className="btn btn-secondary" style={{ fontSize: '1.1rem', padding: '1rem 2rem' }}>
            <Leaf size={20} /> Analyze Diet & Skincare <ArrowRight size={18} />
          </button>
        </div>
      </section>

      {/* 2. Myth vs Fact Carousel */}
      <section className="myth-carousel">
        <h2 style={{ marginBottom: '2rem' }}>Health Myths Debunked</h2>
        <div className="myth-slide" key={currentMyth}>
          <div>
            <span className="myth-label myth">Myth</span>
            <p className="myth-text">"{myths[currentMyth].myth}"</p>
          </div>
          <div>
            <span className="myth-label fact">Fact</span>
            <p className="myth-text" style={{ color: 'var(--primary)' }}>{myths[currentMyth].fact}</p>
          </div>
        </div>
        <div className="carousel-controls">
          <button className="carousel-btn" onClick={prevMyth}><ChevronLeft size={24} /></button>
          <button className="carousel-btn" onClick={nextMyth}><ChevronRight size={24} /></button>
        </div>
      </section>

      {/* 1. Empowerment Over Fears */}
      <section style={{ marginBottom: '4rem' }}>
        <h2 className="section-title">The Power of Lifestyle Choices</h2>
        <p style={{ textAlign: 'center', marginBottom: '2rem', color: 'var(--text-muted)', maxWidth: '700px', margin: '0 auto 3rem auto' }}>
          Small habits make a big difference. Click on any category below to learn more about how your choices actively protect your body.
        </p>
        <div className="grid-3">
          <div className="card clickable-card" onClick={() => setActiveModal('lifestyle')}>
            <h3 style={{ color: 'var(--primary)', marginBottom: '1rem' }}>🧬 Lifestyle & Habits</h3>
            <p>Quitting smoking, reducing alcohol intake, and exercising daily actively protect your DNA from mutating.</p>
            <p style={{ marginTop: '1rem', color: 'var(--secondary)', fontWeight: 600, fontSize: '0.9rem' }}>Click to read more &rarr;</p>
          </div>
          <div className="card clickable-card" onClick={() => setActiveModal('diet')}>
            <h3 style={{ color: 'var(--primary)', marginBottom: '1rem' }}>🥦 Diet & Nutrition</h3>
            <p>Avoiding highly processed meats and eating a diet rich in antioxidants shields your cellular structure.</p>
            <p style={{ marginTop: '1rem', color: 'var(--secondary)', fontWeight: 600, fontSize: '0.9rem' }}>Click to read more &rarr;</p>
          </div>
          <div className="card clickable-card" onClick={() => setActiveModal('env')}>
            <h3 style={{ color: 'var(--primary)', marginBottom: '1rem' }}>🧴 Environmental</h3>
            <p>Choosing paraben-free, sulfate-free, and natural products protects your long-term skin health.</p>
            <p style={{ marginTop: '1rem', color: 'var(--secondary)', fontWeight: 600, fontSize: '0.9rem' }}>Click to read more &rarr;</p>
          </div>
        </div>
      </section>

      {/* Modals for Deep Dives */}
      {activeModal === 'lifestyle' && (
        <div className="modal-overlay" onClick={() => setActiveModal(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header bg-lifestyle">
              <button className="modal-close" onClick={() => setActiveModal(null)}><X size={24}/></button>
              <h2 style={{ color: 'white', fontSize: '2.5rem', marginBottom: '0.5rem' }}>Lifestyle & Habits</h2>
              <p style={{ fontSize: '1.2rem', opacity: 0.9 }}>How your daily routines build your defense.</p>
            </div>
            <div className="modal-body">
              <div className="modal-section">
                <h4><Heart size={20}/> How Quitting Smoking Helps</h4>
                <p>Smoking introduces carcinogens that directly damage the DNA in your lung cells. When you quit, your body immediately begins repairing this damage. Within 10 years of quitting, your risk of lung cancer drops by 50% compared to a smoker.</p>
              </div>
              <div className="modal-section">
                <h4><Dumbbell size={20}/> The Benefit of Exercise</h4>
                <p>Regular physical activity helps regulate your hormones, particularly estrogen and insulin, which can fuel cancer growth if levels are too high. Exercise also boosts your immune system, helping your body detect and destroy damaged cells faster.</p>
              </div>
              <div className="modal-section">
                <h4><Activity size={20}/> Reducing Alcohol Intake</h4>
                <p>When your body processes alcohol, it produces acetaldehyde—a toxic chemical that damages DNA and prevents your body from repairing it. Cutting back on alcohol significantly lowers your risk of liver, breast, and colon cancers.</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {activeModal === 'diet' && (
        <div className="modal-overlay" onClick={() => setActiveModal(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header bg-diet">
              <button className="modal-close" onClick={() => setActiveModal(null)}><X size={24}/></button>
              <h2 style={{ color: 'white', fontSize: '2.5rem', marginBottom: '0.5rem' }}>Diet & Nutrition</h2>
              <p style={{ fontSize: '1.2rem', opacity: 0.9 }}>Fueling your body for resilience.</p>
            </div>
            <div className="modal-body">
              <div className="modal-section">
                <h4><Leaf size={20}/> The Power of Antioxidants</h4>
                <p>Free radicals are unstable molecules that damage cells and lead to cancer. Antioxidants (found heavily in berries, leafy greens, and nuts) neutralize these free radicals, acting as a biological shield for your cellular structure.</p>
              </div>
              <div className="modal-section">
                <h4><ShieldCheck size={20}/> Avoiding Processed Meats</h4>
                <p>Processed meats like bacon and hot dogs often contain nitrites used for preservation. During digestion, these can form N-nitroso compounds, which are known carcinogens strongly linked to colorectal and stomach cancers.</p>
              </div>
              <div className="modal-section">
                <h4><Activity size={20}/> Limiting High-Heat Cooking</h4>
                <p>Cooking meats at very high temperatures (like charring or heavy grilling) creates chemicals called HCAs and PAHs. Marinating your meat beforehand or using lower cooking temperatures can drastically reduce the formation of these compounds.</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {activeModal === 'env' && (
        <div className="modal-overlay" onClick={() => setActiveModal(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header bg-env">
              <button className="modal-close" onClick={() => setActiveModal(null)}><X size={24}/></button>
              <h2 style={{ color: 'white', fontSize: '2.5rem', marginBottom: '0.5rem' }}>Environmental & Skincare</h2>
              <p style={{ fontSize: '1.2rem', opacity: 0.9 }}>Protecting your body's largest organ.</p>
            </div>
            <div className="modal-body">
              <div className="modal-section">
                <h4><Droplets size={20}/> Avoiding Parabens & Phthalates</h4>
                <p>These chemicals are commonly used as preservatives and fragrances in cosmetics. They can act as "endocrine disruptors," meaning they mimic hormones like estrogen in the body. Long-term exposure is being studied for links to hormone-sensitive cancers.</p>
              </div>
              <div className="modal-section">
                <h4><ShieldCheck size={20}/> Sun Protection</h4>
                <p>UV radiation from the sun directly damages the DNA in skin cells, which is the primary cause of melanoma. Using a broad-spectrum sunscreen daily creates a physical and chemical barrier that reflects or absorbs these harmful rays.</p>
              </div>
              <div className="modal-section">
                <h4><Leaf size={20}/> Choosing Natural Alternatives</h4>
                <p>Many cosmetic products contain hidden compounds like formaldehyde releasers or unrefined talc (which can sometimes be contaminated with asbestos). Opting for transparent, naturally-derived skincare products minimizes your exposure to volatile airborne or dermal toxins.</p>
              </div>
            </div>
          </div>
        </div>
      )}


      {/* 3. How It Works */}
      <section style={{ marginBottom: '4rem' }}>
        <h2 className="section-title">How It Works</h2>
        <div className="grid-3">
          <div className="feature-card card">
            <div className="feature-icon"><Activity size={32} /></div>
            <h3>1. Choose a Tool</h3>
            <p>Select either our ML-powered Symptom Checker or our Database-backed Chemical Analyzer.</p>
          </div>
          <div className="feature-card card">
            <div className="feature-icon"><Stethoscope size={32} /></div>
            <h3>2. Tell Us About You</h3>
            <p>Input your current symptoms, daily diet, or skincare products securely and anonymously.</p>
          </div>
          <div className="feature-card card">
            <div className="feature-icon"><ShieldCheck size={32} /></div>
            <h3>3. Get Instant Insights</h3>
            <p>Receive a personalized risk breakdown and actionable insights to improve your health.</p>
          </div>
        </div>
      </section>
    </div>
  );
}
