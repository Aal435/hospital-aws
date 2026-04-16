import React, { useState, useEffect } from 'react';
import { patientService } from '../services/api';
import '../styles/CRUD.css';

export default function PatientsPage() {
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    date_of_birth: '',
    phone: '',
    medical_history: ''
  });
  const [error, setError] = useState('');

  useEffect(() => {
    fetchPatients();
  }, []);

  const fetchPatients = async () => {
    try {
      const response = await patientService.getAll();
      setPatients(response.data);
    } catch (err) {
      setError('Error fetching patients');
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await patientService.create(formData);
      setFormData({ name: '', date_of_birth: '', phone: '', medical_history: '' });
      setShowForm(false);
      fetchPatients();
    } catch (err) {
      setError(err.response?.data?.error || 'Error creating patient');
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this patient?')) {
      try {
        await patientService.delete(id);
        fetchPatients();
      } catch (err) {
        setError('Error deleting patient');
      }
    }
  };

  if (loading) return <div className="loading">Loading...</div>;

  return (
    <div className="crud-container">
      <h1>Patient Management</h1>
      {error && <div className="error-message">{error}</div>}
      
      <button className="btn-primary" onClick={() => setShowForm(!showForm)}>
        {showForm ? 'Cancel' : 'Add New Patient'}
      </button>

      {showForm && (
        <form className="crud-form" onSubmit={handleCreate}>
          <div className="form-group">
            <label>Name</label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({...formData, name: e.target.value})}
              required
            />
          </div>
          <div className="form-group">
            <label>Date of Birth</label>
            <input
              type="date"
              value={formData.date_of_birth}
              onChange={(e) => setFormData({...formData, date_of_birth: e.target.value})}
            />
          </div>
          <div className="form-group">
            <label>Phone</label>
            <input
              type="tel"
              value={formData.phone}
              onChange={(e) => setFormData({...formData, phone: e.target.value})}
            />
          </div>
          <div className="form-group">
            <label>Medical History</label>
            <textarea
              value={formData.medical_history}
              onChange={(e) => setFormData({...formData, medical_history: e.target.value})}
            />
          </div>
          <button type="submit">Create Patient</button>
        </form>
      )}

      <table className="crud-table">
        <thead>
          <tr>
            <th>Name</th>
            <th>Date of Birth</th>
            <th>Phone</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {patients.map(patient => (
            <tr key={patient.id}>
              <td>{patient.name}</td>
              <td>{patient.date_of_birth}</td>
              <td>{patient.phone}</td>
              <td>
                <button className="btn-delete" onClick={() => handleDelete(patient.id)}>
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
