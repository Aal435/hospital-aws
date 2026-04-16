import React from 'react';
import { useNavigate } from 'react-router-dom';
import '../styles/Navigation.css';

export default function NavBar() {
  const navigate = useNavigate();

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    navigate('/login');
  };

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <h2 className="navbar-title">Hospital Management System</h2>
        <ul className="navbar-links">
          <li><a href="/dashboard">Dashboard</a></li>
          <li><a href="/patients">Patients</a></li>
          <li><a href="/services">Services</a></li>
          <li><a href="/appointments">Appointments</a></li>
          <li><a href="/medications">Medications</a></li>
          <li><a href="/reports/environmental">Environmental Report</a></li>
          <li><button onClick={handleLogout} className="logout-btn">Logout</button></li>
        </ul>
      </div>
    </nav>
  );
}
