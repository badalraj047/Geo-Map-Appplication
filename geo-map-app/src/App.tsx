import React from 'react';
import MapComponent from './components/MapContainer';
import { Toolbar } from './components/Toolbar';
import { Notification } from './components/Notification';
import { GeoProvider } from './context/GeoContext';

function App() {
  return (
    <GeoProvider>
      <div style={{ display: 'flex', height: '100vh', width: '100vw', overflow: 'hidden' }}>
        <Toolbar />
        <div style={{ flex: 1, position: 'relative' }}>
          <Notification />
          <MapComponent />
        </div>
      </div>
    </GeoProvider>
  );
}

export default App;