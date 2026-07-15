import React from 'react';
import { AlertTriangle, CheckCircle, Info, Activity } from 'lucide-react';

export default function AnalysisResults({ report }) {
  const { analysis } = report;
  if (!analysis) return null;

  const getRiskClass = (risk) => {
    if (risk === 'urgent') return 'risk-urgent';
    if (risk === 'monitor') return 'risk-monitor';
    return 'risk-normal';
  };

  const metrics = analysis.metrics || [];
  const normalCount = metrics.filter(m => m.status === 'normal').length;
  const flaggedCount = metrics.filter(m => m.status === 'low' || m.status === 'high').length;
  const criticalCount = metrics.filter(m => m.status === 'critical').length;

  return (
    <div className="results-view">
      <div className="results-header">
        <div>
          <h2>{analysis.report_type}</h2>
          <p className="subtitle">{report.filename} • {new Date(report.created_at).toLocaleDateString()}</p>
        </div>
        <div className={`risk-badge ${getRiskClass(analysis.risk_level)}`}>
          {analysis.risk_level === 'normal' && <CheckCircle size={18} />}
          {analysis.risk_level === 'monitor' && <AlertTriangle size={18} />}
          {analysis.risk_level === 'urgent' && <Activity size={18} />}
          <span>{analysis.risk_level.toUpperCase()}</span>
        </div>
      </div>

      <div className="summary-card glass">
        <h3>🩺 AI Summary</h3>
        <p>{analysis.summary}</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-num">{metrics.length}</div>
          <div className="stat-label">Total Tests</div>
        </div>
        <div className="stat-card stat-green">
          <div className="stat-num">{normalCount}</div>
          <div className="stat-label">Normal</div>
        </div>
        <div className="stat-card stat-yellow">
          <div className="stat-num">{flaggedCount}</div>
          <div className="stat-label">Flagged</div>
        </div>
        <div className="stat-card stat-red">
          <div className="stat-num">{criticalCount}</div>
          <div className="stat-label">Critical</div>
        </div>
      </div>

      <div className="metrics-table-wrapper glass">
        <h3>📊 Lab Values</h3>
        {metrics.length === 0 ? <p style={{color:"var(--text-secondary)"}}>No lab values found.</p> : 
        <table className="metrics-table">
          <thead>
            <tr>
              <th>Test Name</th>
              <th>Value</th>
              <th>Range</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {metrics.map(m => (
              <tr key={m.id}>
                <td>{m.name}</td>
                <td className={`val-${m.status}`}>{m.value} <span className="unit">{m.unit}</span></td>
                <td>{m.reference_min !== null ? `${m.reference_min} - ${m.reference_max}` : ''}</td>
                <td><span className={`status-chip chip-${m.status}`}>{m.status}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
        }
      </div>

      {analysis.medicines && analysis.medicines.length > 0 && (
        <div className="metrics-table-wrapper glass">
          <h3>💊 Prescribed Medicines</h3>
          <table className="metrics-table">
            <thead>
              <tr>
                <th>Medicine Name</th>
                <th>Dosage</th>
                <th>Frequency</th>
                <th>Duration</th>
              </tr>
            </thead>
            <tbody>
              {analysis.medicines.map((med, idx) => (
                <tr key={idx}>
                  <td style={{color:"var(--cyan)", fontWeight:"bold"}}>{med.name}</td>
                  <td>{med.dosage}</td>
                  <td>{med.frequency}</td>
                  <td>{med.duration}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="recommendations-card glass">
        <h3>💡 Recommendations</h3>
        <ul>
          {analysis.recommendations.map((r, i) => <li key={i}>{r}</li>)}
        </ul>
      </div>

      <div className="disclaimer-alert">
        <Info size={16} />
        <p>{analysis.disclaimer}</p>
      </div>
    </div>
  );
}
