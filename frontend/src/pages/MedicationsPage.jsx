import React, { useState, useEffect } from 'react';
import { medicationService, patientService } from '../services/api';
import '../styles/CRUD.css';

export default function MedicationsPage() {
  const [medications, setMedications] = useState([]);
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    patient_id: '',
    medication_name: '',
    dosage: '',
    frequency: '',
    start_date: '',
    end_date: '',
    notes: ''
  });
  const [error, setError] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [medsRes, ptsRes] = await Promise.all([
        medicationService.getAll(),
        patientService.getAll()
      ]);
      
      setMedications(medsRes.data);
      setPatients(ptsRes.data);
    } catch (err) {
      setError('Error fetching data');
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await medicationService.create(formData);
      setFormData({
        patient_id: '',
        medication_name: '',
        dosage: '',
        frequency: '',
        start_date: '',
        end_date: '',
        notes: ''
      });
      setShowForm(false);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || 'Error creating medication');
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this medication?')) {
      try {
        await medicationService.delete(id);
        fetchData();
      } catch (err) {
        setError('Error deleting medication');
      }
    }
  };

  if (loading) return <div className="loading">Loading...</div>;

  return (
    <div className="crud-container">
      <h1>Medication Tracking</h1>
      {error && <div className="error-message">{error}</div>}
      
      <button className="btn-primary" onClick={() => setShowForm(!showForm)}>
        {showForm ? 'Cancel' : 'Add Medication'}
      </button>

      {showForm && (
        <form className="crud-form" onSubmit={handleCreate}>
          <div className="form-group">
            <label>Patient</label>
            <select
              value={formData.patient_id}
              onChange={(e) => setFormData({...formData, patient_id: e.target.value})}
              required
            >
              <option value="">Select Patient</option>
              {patients.map(p => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label>Medication Name</label>
            <input
              type="text"
              value={formData.medication_name}
              onChange={(e) => setFormData({...formData, medication_name: e.target.value})}
              required
            />
          </div>
          <div className="form-group">
            <label>Dosage</label>
            <input
              type="text"
              value={formData.dosage}
              onChange={(e) => setFormData({...formData, dosage: e.target.value})}
            />
          </div>
          <div className="form-group">
            <label>Frequency</label>
            <input
              type="text"
              placeholder="e.g., Twice daily"
              value={formData.frequency}
              onChange={(e) => setFormData({...formData, frequency: e.target.value})}
            />
          </div>
          <div className="form-group">
            <label>Start Date</label>
            <input
              type="date"
              value={formData.start_date}
              onChange={(e) => setFormData({...formData, start_date: e.target.value})}
            />
          </div>
          <div className="form-group">
            <label>End Date</label>
            <input
              type="date"
              value={formData.end_date}
              onChange={(e) => setFormData({...formData, end_date: e.target.value})}
            />
          </div>
          <div className="form-group">
            <label>Notes</label>
            <textarea
              value={formData.notes}
              onChange={(e) => setFormData({...formData, notes: e.target.value})}
            />
          </div>
          <button type="submit">Add Medication</button>
        </form>
      )}

      <table className="crud-table">
        <thead>
          <tr>
            <th>Medication Name</th>
            <th>Patient ID</th>
            <th>Dosage</th>
            <th>Frequency</th>
            <th>Start Date</th>
            <th>End Date</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {medications.map(med => (
            <tr key={med.id}>
              <td>{med.medication_name}</td>
              <td>{med.patient_id}</td>
              <td>{med.dosage}</td>
              <td>{med.frequency}</td>
              <td>{med.start_date}</td>
              <td>{med.end_date}</td>
              <td>
                <button className="btn-delete" onClick={() => handleDelete(med.id)}>
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
