import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { patientService, appointmentService, serviceService } from '../services/api';
import '../styles/Dashboard.css';

export default function DashboardPage() {
  const [patients, setPatients] = useState([]);
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const [patientsRes, appointmentsRes] = await Promise.all([
        patientService.getAll(),
        appointmentService.getAll()
      ]);
      
      setPatients(patientsRes.data);
      setAppointments(appointmentsRes.data);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="loading">Loading...</div>;

  return (
    <div className="dashboard-container">
      <h1>Dashboard</h1>
      <div className="dashboard-grid">
        <div className="dashboard-card">
          <h2>Patients</h2>
          <p className="stat-number">{patients.length}</p>
          <button onClick={() => navigate('/patients')}>Manage Patients</button>
        </div>
        <div className="dashboard-card">
          <h2>Appointments</h2>
          <p className="stat-number">{appointments.length}</p>
          <button onClick={() => navigate('/appointments')}>View Appointments</button>
        </div>
        <div className="dashboard-card">
          <h2>Medications</h2>
          <button onClick={() => navigate('/medications')}>Track Medications</button>
        </div>
        <div className="dashboard-card">
          <h2>Environmental Health</h2>
          <button onClick={() => navigate('/reports/environmental')}>View Report</button>
        </div>
      </div>
      
      <div className="recent-section">
        <h3>Recent Appointments</h3>
        {appointments.length > 0 ? (
          <table>
            <thead>
              <tr>
                <th>Patient ID</th>
                <th>Date</th>
                <th>Time</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {appointments.slice(0, 5).map(apt => (
                <tr key={apt.id}>
                  <td>{apt.patient_id}</td>
                  <td>{apt.appointment_date}</td>
                  <td>{apt.appointment_time}</td>
                  <td>{apt.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p>No appointments yet</p>
        )}
      </div>
    </div>
  );
}
