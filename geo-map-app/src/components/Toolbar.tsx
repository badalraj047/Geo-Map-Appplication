import React from 'react';
import { useGeo } from '../context/GeoContext';

export const Toolbar: React.FC = () => {
  const { features, exportGeoJSON, clearAll } = useGeo();

  return (
    <div style={{
      width: '300px',
      background: '#f8f9fa',
      borderRight: '1px solid #ddd',
      display: 'flex',
      flexDirection: 'column',
      padding: '20px',
      boxShadow: '2px 0 5px rgba(0,0,0,0.1)'
    }}>
      <h2 style={{ margin: '0 0 20px 0', fontSize: '1.2rem', color: '#333' }}>Geo Manager</h2>
      
      <div style={{ flex: 1, overflowY: 'auto' }}>
        <h3 style={{ fontSize: '1rem', borderBottom: '1px solid #ccc', paddingBottom: '5px' }}>Layers ({features.length})</h3>
        <ul style={{ listStyle: 'none', padding: 0 }}>
          {features.map(f => (
            <li key={f.id} style={{
              background: '#fff', border: '1px solid #eee', 
              padding: '10px', marginBottom: '8px', borderRadius: '4px',
              fontSize: '0.9rem'
            }}>
              <strong>{f.properties.shapeType}</strong><br/>
              <span style={{ fontSize: '0.75rem', color: '#666' }}>ID: {f.id.slice(0,8)}...</span>
            </li>
          ))}
          {features.length === 0 && <p style={{ color: '#777', fontSize: '0.9rem' }}>No shapes drawn yet.</p>}
        </ul>
      </div>

      <div style={{ marginTop: '20px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
        <button 
          onClick={exportGeoJSON}
          disabled={features.length === 0}
          style={{
            padding: '10px', background: '#007bff', color: 'white', border: 'none',
            borderRadius: '4px', cursor: features.length === 0 ? 'not-allowed' : 'pointer',
            opacity: features.length === 0 ? 0.6 : 1
          }}
        >
          Download GeoJSON
        </button>
        <button 
          onClick={clearAll}
          style={{
            padding: '10px', background: '#dc3545', color: 'white', border: 'none',
            borderRadius: '4px', cursor: 'pointer'
          }}
        >
          Clear All
        </button>
      </div>
    </div>
  );
};