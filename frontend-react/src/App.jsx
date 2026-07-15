import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Upload, FileText, LayoutDashboard, CheckCircle, AlertTriangle, AlertCircle } from 'lucide-react';
import UploadZone from './components/UploadZone';
import ReportDashboard from './components/ReportDashboard';
import AnalysisResults from './components/AnalysisResults';
import './App.css';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001/api';

// Config to bypass localtunnel warning page
const axiosConfig = {
  headers: {
    'bypass-tunnel-reminder': 'true'
  }
};

function App() {
  const [view, setView] = useState('upload'); // 'upload', 'processing', 'results', 'dashboard'
  const [reports, setReports] = useState([]);
  const [currentReport, setCurrentReport] = useState(null);
  const [modelStatus, setModelStatus] = useState({ loading: true });

  useEffect(() => {
    checkModelStatus();
    loadDashboard();
  }, []);

  const checkModelStatus = async () => {
    try {
      const res = await axios.get(`${API_BASE}/health`, axiosConfig);
      setModelStatus({ loading: false, data: res.data });
    } catch (err) {
      setModelStatus({ loading: false, error: 'Backend offline' });
    }
  };

  const loadDashboard = async () => {
    try {
      const res = await axios.get(`${API_BASE}/reports/?limit=50`, axiosConfig);
      setReports(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleFileUpload = async (file, language = "English") => {
    const formData = new FormData();
    formData.append('file', file);
    setView('processing');
    try {
      const res = await axios.post(`${API_BASE}/reports/upload?language=${language}`, formData, axiosConfig);
      const reportId = res.data.id;
      pollReportStatus(reportId);
    } catch (err) {
      alert('Upload failed: ' + (err.response?.data?.detail || err.message));
      setView('upload');
    }
  };

  const pollReportStatus = (reportId) => {
    let attempts = 0;
    const interval = setInterval(async () => {
      attempts++;
      if (attempts > 60) {
        clearInterval(interval);
        alert('Analysis took too long. Check dashboard later.');
        setView('dashboard');
        return;
      }
      try {
        const res = await axios.get(`${API_BASE}/reports/${reportId}`, axiosConfig);
        if (res.data.status === 'done') {
          clearInterval(interval);
          setCurrentReport(res.data);
          setView('results');
          loadDashboard();
        } else if (res.data.status === 'error') {
          clearInterval(interval);
          alert('Analysis failed.');
          setView('upload');
        }
      } catch (err) {
        console.error(err);
      }
    }, 2000);
  };

  const openReport = async (reportId) => {
    try {
      const res = await axios.get(`${API_BASE}/reports/${reportId}`, axiosConfig);
      setCurrentReport(res.data);
      setView('results');
    } catch (err) {
      alert('Failed to load report');
    }
  };

  return (
    <div className="app-layout">
      <nav className="navbar glass">
        <div className="nav-brand" onClick={() => setView('upload')}>
          <div className="nav-logo">🏥</div>
          <div>
            <div className="nav-title gradient-text">MediScan AI</div>
            <div className="nav-subtitle">Medical Report Analyser</div>
          </div>
        </div>
        <div className="nav-status">
          {modelStatus.loading ? '⏳ Checking model...' : modelStatus.error ? '🔴 Offline' : `✅ ${modelStatus.data.model} (Local)`}
        </div>
      </nav>

      <div className="main-content">
        <aside className="sidebar">
          <button className={`nav-btn ${view === 'upload' ? 'active' : ''}`} onClick={() => setView('upload')}>
            <Upload size={18} /> Upload Report
          </button>
          <button className={`nav-btn ${view === 'dashboard' ? 'active' : ''}`} onClick={() => setView('dashboard')}>
            <LayoutDashboard size={18} /> Dashboard
          </button>
          <div className="divider" />
          <div className="sidebar-history">
            <h4>Recent Reports</h4>
            {reports.slice(0, 10).map(r => (
              <div key={r.id} className="history-item" onClick={() => openReport(r.id)}>
                <FileText size={14} /> {r.filename}
              </div>
            ))}
          </div>
        </aside>

        <main className="content-area">
          {view === 'upload' && <UploadZone onUpload={handleFileUpload} />}
          {view === 'processing' && (
            <div className="processing-view">
              <div className="spinner-large"></div>
              <h2>Analysing Report...</h2>
              <p>Extracting text and running local AI model.</p>
            </div>
          )}
          {view === 'dashboard' && <ReportDashboard reports={reports} onOpen={openReport} onUpload={() => setView('upload')} />}
          {view === 'results' && currentReport && <AnalysisResults report={currentReport} />}
        </main>
      </div>
    </div>
  );
}

export default App;
