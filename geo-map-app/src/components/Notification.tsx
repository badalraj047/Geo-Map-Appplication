import React, { useEffect } from 'react';
import { useGeo } from '../context/GeoContext';

export const Notification: React.FC = () => {
  const { error, setError } = useGeo();

  useEffect(() => {
    if (error) {
      const timer = setTimeout(() => setError(null), 5000);
      return () => clearTimeout(timer);
    }
  }, [error, setError]);

  if (!error) return null;

  return (
    <div style={{
      position: 'absolute', top: 20, left: '50%', transform: 'translateX(-50%)',
      zIndex: 2000, background: '#ffdddd', borderLeft: '6px solid #f44336',
      padding: '10px 20px', borderRadius: '4px', boxShadow: '0 2px 5px rgba(0,0,0,0.2)'
    }}>
      <span style={{ fontWeight: 'bold', color: '#d32f2f' }}>Error: </span> {error}
    </div>
  );
};