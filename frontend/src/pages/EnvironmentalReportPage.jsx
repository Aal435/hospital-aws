import React, { useState, useEffect } from 'react';
import { environmentalService } from '../services/api';
import '../styles/Reports.css';

export default function EnvironmentalReportPage() {
  const [report, setReport] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    metric_name: '',
    metric_value: '',
    unit: '',
    location: ''
  });
  const [error, setError] = useState('');

  useEffect(() => {
    fetchReport();
  }, []);

  const fetchReport = async () => {
    try {
      const response = await environmentalService.getReport();
      setReport(response.data.report);
    } catch (err) {
      setError('Error fetching environmental report');
    } finally {
      setLoading(false);
    }
  };

  const handleAddMetric = async (e) => {
    e.preventDefault();
    try {
      await environmentalService.addMetric(formData);
      setFormData({
        metric_name: '',
        metric_value: '',
        unit: '',
        location: ''
      });
      setShowForm(false);
      fetchReport();
    } catch (err) {
      setError(err.response?.data?.error || 'Error adding metric');
    }
  };

  if (loading) return <div className="loading">Loading...</div>;

  return (
    <div className="report-container">
      <h1>Environmental Health Report</h1>
      {error && <div className="error-message">{error}</div>}
      
      <button className="btn-primary" onClick={() => setShowForm(!showForm)}>
        {showForm ? 'Cancel' : 'Add Metric'}
      </button>

      {showForm && (
        <form className="report-form" onSubmit={handleAddMetric}>
          <div className="form-group">
            <label>Metric Name</label>
            <input
              type="text"
              placeholder="e.g., Air Quality, Water Quality"
              value={formData.metric_name}
              onChange={(e) => setFormData({...formData, metric_name: e.target.value})}
              required
            />
          </div>
          <div className="form-group">
            <label>Value</label>
            <input
              type="number"
              step="0.01"
              value={formData.metric_value}
              onChange={(e) => setFormData({...formData, metric_value: e.target.value})}
              required
            />
          </div>
          <div className="form-group">
            <label>Unit</label>
            <input
              type="text"
              placeholder="e.g., ppm, mg/L"
              value={formData.unit}
              onChange={(e) => setFormData({...formData, unit: e.target.value})}
            />
          </div>
          <div className="form-group">
            <label>Location</label>
            <input
              type="text"
              placeholder="e.g., Main Ward"
              value={formData.location}
              onChange={(e) => setFormData({...formData, location: e.target.value})}
            />
          </div>
          <button type="submit">Add Metric</button>
        </form>
      )}

      <div className="report-grid">
        {report.length > 0 ? (
          report.map((item, idx) => (
            <div key={idx} className="metric-card">
              <h3>{item.metric_name}</h3>
              <div className="metric-value">
                <p>Current: {item.average_value?.toFixed(2)} {item.unit}</p>
                <p>Max: {item.max_value?.toFixed(2)}</p>
                <p>Min: {item.min_value?.toFixed(2)}</p>
              </div>
            </div>
          ))
        ) : (
          <p>No environmental data available</p>
        )}
      </div>
    </div>
  );
}
