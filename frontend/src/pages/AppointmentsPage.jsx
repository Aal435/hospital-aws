import React, { useState, useEffect } from 'react';
import { appointmentService, patientService, serviceService } from '../services/api';
import '../styles/CRUD.css';

export default function AppointmentsPage() {
  const [appointments, setAppointments] = useState([]);
  const [patients, setPatients] = useState([]);
  const [services, setServices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    patient_id: '',
    service_id: '',
    appointment_date: '',
    appointment_time: '',
    notes: ''
  });
  const [error, setError] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [aptsRes, ptsRes, svcsRes] = await Promise.all([
        appointmentService.getAll(),
        patientService.getAll(),
        serviceService.getAll()
      ]);
      
      setAppointments(aptsRes.data);
      setPatients(ptsRes.data);
      setServices(svcsRes.data);
    } catch (err) {
      setError('Error fetching data');
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await appointmentService.create(formData);
      setFormData({
        patient_id: '',
        service_id: '',
        appointment_date: '',
        appointment_time: '',
        notes: ''
      });
      setShowForm(false);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || 'Error creating appointment');
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this appointment?')) {
      try {
        await appointmentService.delete(id);
        fetchData();
      } catch (err) {
        setError('Error deleting appointment');
      }
    }
  };

  if (loading) return <div className="loading">Loading...</div>;

  return (
    <div className="crud-container">
      <h1>Appointments & Service Booking</h1>
      {error && <div className="error-message">{error}</div>}
      
      <button className="btn-primary" onClick={() => setShowForm(!showForm)}>
        {showForm ? 'Cancel' : 'Book New Appointment'}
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
            <label>Service</label>
            <select
              value={formData.service_id}
              onChange={(e) => setFormData({...formData, service_id: e.target.value})}
              required
            >
              <option value="">Select Service</option>
              {services.map(s => (
                <option key={s.id} value={s.id}>{s.name} (${s.cost})</option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label>Date</label>
            <input
              type="date"
              value={formData.appointment_date}
              onChange={(e) => setFormData({...formData, appointment_date: e.target.value})}
              required
            />
          </div>
          <div className="form-group">
            <label>Time</label>
            <input
              type="time"
              value={formData.appointment_time}
              onChange={(e) => setFormData({...formData, appointment_time: e.target.value})}
              required
            />
          </div>
          <div className="form-group">
            <label>Notes</label>
            <textarea
              value={formData.notes}
              onChange={(e) => setFormData({...formData, notes: e.target.value})}
            />
          </div>
          <button type="submit">Create Appointment</button>
        </form>
      )}

      <table className="crud-table">
        <thead>
          <tr>
            <th>Patient ID</th>
            <th>Service ID</th>
            <th>Date</th>
            <th>Time</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {appointments.map(apt => (
            <tr key={apt.id}>
              <td>{apt.patient_id}</td>
              <td>{apt.service_id}</td>
              <td>{apt.appointment_date}</td>
              <td>{apt.appointment_time}</td>
              <td>{apt.status}</td>
              <td>
                <button className="btn-delete" onClick={() => handleDelete(apt.id)}>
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
