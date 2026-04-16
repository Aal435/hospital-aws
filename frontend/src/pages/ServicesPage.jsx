import React, { useState, useEffect } from 'react';
import { serviceService } from '../services/api';
import '../styles/CRUD.css';

export default function ServicesPage() {
  const [services, setServices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    cost: '',
    duration_minutes: ''
  });
  const [error, setError] = useState('');

  useEffect(() => {
    fetchServices();
  }, []);

  const fetchServices = async () => {
    try {
      const response = await serviceService.getAll();
      setServices(response.data);
      setLoading(false);
    } catch (err) {
      setError('Error fetching services');
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        await serviceService.update(editingId, formData);
        setEditingId(null);
      } else {
        await serviceService.create(formData);
      }
      setFormData({ name: '', description: '', cost: '', duration_minutes: '' });
      setShowForm(false);
      fetchServices();
    } catch (err) {
      setError(err.response?.data?.error || 'Error saving service');
    }
  };

  const handleEdit = (service) => {
    setEditingId(service.id);
    setFormData({
      name: service.name,
      description: service.description || '',
      cost: service.cost || '',
      duration_minutes: service.duration_minutes || ''
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this service?')) {
      try {
        await serviceService.delete(id);
        fetchServices();
      } catch (err) {
        setError('Error deleting service');
      }
    }
  };

  const handleCancel = () => {
    setShowForm(false);
    setEditingId(null);
    setFormData({ name: '', description: '', cost: '', duration_minutes: '' });
  };

  if (loading) return <div className="loading">Loading...</div>;

  return (
    <div className="crud-container">
      <h1>Service Management</h1>
      {error && <div className="error-message">{error}</div>}
      
      <button className="btn-primary" onClick={() => setShowForm(!showForm)}>
        {showForm ? 'Cancel' : 'Add New Service'}
      </button>

      {showForm && (
        <form className="crud-form" onSubmit={handleCreate}>
          <div className="form-group">
            <label>Service Name</label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({...formData, name: e.target.value})}
              required
            />
          </div>
          <div className="form-group">
            <label>Description</label>
            <textarea
              value={formData.description}
              onChange={(e) => setFormData({...formData, description: e.target.value})}
            />
          </div>
          <div className="form-group">
            <label>Cost (Rp)</label>
            <input
              type="number"
              step="0.01"
              value={formData.cost}
              onChange={(e) => setFormData({...formData, cost: e.target.value})}
            />
          </div>
          <div className="form-group">
            <label>Duration (minutes)</label>
            <input
              type="number"
              value={formData.duration_minutes}
              onChange={(e) => setFormData({...formData, duration_minutes: e.target.value})}
            />
          </div>
          <button type="submit">{editingId ? 'Update Service' : 'Create Service'}</button>
        </form>
      )}

      <table className="crud-table">
        <thead>
          <tr>
            <th>Service Name</th>
            <th>Description</th>
            <th>Cost</th>
            <th>Duration (min)</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {services.map(service => (
            <tr key={service.id}>
              <td>{service.name}</td>
              <td>{service.description}</td>
              <td>${service.cost}</td>
              <td>{service.duration_minutes}</td>
              <td>
                <button className="btn-edit" onClick={() => handleEdit(service)}>
                  Edit
                </button>
                <button className="btn-delete" onClick={() => handleDelete(service.id)}>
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
