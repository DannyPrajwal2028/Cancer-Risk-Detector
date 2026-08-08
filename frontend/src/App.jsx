import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import Home from './components/Home';
import SymptomChecker from './components/SymptomChecker';
import ChemicalAnalyzer from './components/ChemicalAnalyzer';
import AnimatedBackground from './components/AnimatedBackground';
import { Activity } from 'lucide-react';

function Navigation() {
  const location = useLocation();
  
  return (
    <nav className="navbar">
      <Link to="/" className="nav-brand">
        <Activity size={28} />
        Cancer Risk Triage Tool
      </Link>
      <div className="nav-links">
        <Link to="/" className={`nav-link ${location.pathname === '/' ? 'active' : ''}`}>Home</Link>
        <Link to="/symptoms" className={`nav-link ${location.pathname === '/symptoms' ? 'active' : ''}`}>Symptom Checker</Link>
        <Link to="/chemicals" className={`nav-link ${location.pathname === '/chemicals' ? 'active' : ''}`}>Chemical Analyzer</Link>
      </div>
    </nav>
  );
}

function App() {
  return (
    <Router>
      <AnimatedBackground />
      <div className="app-container">
        <Navigation />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/symptoms" element={<SymptomChecker />} />
            <Route path="/chemicals" element={<ChemicalAnalyzer />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
