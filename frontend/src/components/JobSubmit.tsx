import React, { useState } from 'react';
import api from '../api/client';

export const JobSubmit = () => {
  const [formData, setFormData] = useState({
    job_name: 'my-job',
    nodes: 1,
    ntasks: 1,
    time: '01:00:00',
    memory: '1G',
    command_body: 'echo "Hello World"'
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/api/jobs/', formData);
      alert('Job Submitted!');
    } catch (err) {
      alert('Error submitting job');
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <h2>Submit Job</h2>
      <input 
        value={formData.job_name} 
        onChange={e => setFormData({...formData, job_name: e.target.value})} 
        placeholder="Job Name" 
      />
      {/* Add other fields similarly */}
      <textarea 
        value={formData.command_body}
        onChange={e => setFormData({...formData, command_body: e.target.value})}
        placeholder="Commands"
      />
      <button type="submit">Submit</button>
    </form>
  );
};
