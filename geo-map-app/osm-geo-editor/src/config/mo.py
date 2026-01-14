#!/bin/bash

# Create project directory
mkdir -p osm-geo-editor
cd osm-geo-editor

# Create file structure
mkdir -p src/components src/config src/context src/hooks src/types src/utils

# 1. package.json
cat > package.json << 'EOF'
{
  "name": "osm-geo-editor",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "@turf/turf": "^6.5.0",
    "leaflet": "^1.9.4",
    "leaflet-draw": "^1.0.4",
    "lucide-react": "^0.292.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-leaflet": "^4.2.1",
    "uuid": "^9.0.1"
  },
  "devDependencies": {
    "@types/leaflet": "^1.9.8",
    "@types/leaflet-draw": "^1.0.11",
    "@types/react": "^18.2.37",
    "@types/react-dom": "^18.2.15",
    "@types/uuid": "^9.0.7",
    "@vitejs/plugin-react": "^4.2.0",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.31",
    "tailwindcss": "^3.3.5",
    "typescript": "^5.2.2",
    "vite": "^5.0.0"
  }
}
EOF

# 2. vite.config.ts
cat > vite.config.ts << 'EOF'
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
});
EOF

# 3. tailwind.config.js
cat > tailwind.config.js << 'EOF'
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
EOF

# 4. postcss.config.js
cat > postcss.config.js << 'EOF'
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
EOF

# 5. tsconfig.json
cat > tsconfig.json << 'EOF'
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
EOF

# 6. tsconfig.node.json
cat > tsconfig.node.json << 'EOF'
{
  "compilerOptions": {
    "composite": true,
    "skipLibCheck": true,
    "module": "ESNext",
    "moduleResolution": "bundler",
    "allowSyntheticDefaultImports": true
  },
  "include": ["vite.config.ts"]
}
EOF

# 7. index.html
cat > index.html << 'EOF'
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>OSM Geo Editor</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
EOF

# 8. src/config/appConfig.ts
cat > src/config/appConfig.ts << 'EOF'
export const APP_CONFIG = {
  maxShapes: {
    Polygon: 5,
    Rectangle: 5,
    Circle: 5,
    LineString: 10,
  },
  map: {
    center: [51.505, -0.09] as [number, number],
    zoom: 13,
  },
};
EOF

# 9. src/types/index.ts
cat > src/types/index.ts << 'EOF'
import { Feature, Geometry, GeoJsonProperties } from 'geojson';

export type ShapeType = 'Polygon' | 'Rectangle' | 'Circle' | 'LineString';

export interface ExtendedFeature extends Feature<Geometry, GeoJsonProperties> {
  id: string;
  properties: {
    id: string;
    shapeType: ShapeType;
    createdAt: string;
    radius?: number;
    [key: string]: any;
  };
}

export interface ValidationResult {
  isValid: boolean;
  message?: string;
  trimmedFeature?: ExtendedFeature | null;
}
EOF

# 10. src/utils/spatialUtils.ts
cat > src/utils/spatialUtils.ts << 'EOF'
import * as turf from '@turf/turf';
import { ExtendedFeature, ShapeType } from '../types';
import { v4 as uuidv4 } from 'uuid';

export const validateAndTrimFeature = (
  newFeature: ExtendedFeature,
  existingFeatures: ExtendedFeature[]
): ValidationResult => {
  const type = newFeature.properties.shapeType;

  if (type === 'LineString') {
    return { isValid: true, trimmedFeature: newFeature };
  }

  let processingPoly = newFeature;
  if (type === 'Circle' && newFeature.properties.radius) {
    processingPoly = turf.circle(newFeature.geometry as any, newFeature.properties.radius, {
      steps: 64,
      units: 'meters',
      properties: newFeature.properties
    }) as any;
  }

  const obstacles = existingFeatures.filter(f => f.properties.shapeType !== 'LineString');

  for (const obstacle of obstacles) {
    let obstaclePoly = obstacle;
    
    if (obstacle.properties.shapeType === 'Circle' && obstacle.properties.radius) {
      obstaclePoly = turf.circle(obstacle.geometry as any, obstacle.properties.radius, {
        steps: 64,
        units: 'meters'
      }) as any;
    }

    const isEnclosing = turf.booleanContains(processingPoly as any, obstaclePoly as any);
    if (isEnclosing) {
      return { 
        isValid: false, 
        message: 'Invalid Action: New shape cannot fully enclose an existing shape.' 
      };
    }

    const isInside = turf.booleanContains(obstaclePoly as any, processingPoly as any);
    if (isInside) {
      return { 
        isValid: false, 
        message: 'Invalid Action: New shape cannot be fully inside an existing shape.' 
      };
    }
  }

  let trimmedGeo: any = processingPoly;

  for (const obstacle of obstacles) {
    let obstaclePoly = obstacle;
    if (obstacle.properties.shapeType === 'Circle' && obstacle.properties.radius) {
      obstaclePoly = turf.circle(obstacle.geometry as any, obstacle.properties.radius, {
        steps: 64,
        units: 'meters'
      }) as any;
    }

    const intersection = turf.intersect(trimmedGeo, obstaclePoly as any);
    
    if (intersection) {
      const diff = turf.difference(trimmedGeo, obstaclePoly as any);
      
      if (!diff) {
        return { isValid: false, message: 'Shape completely erased by overlap.' };
      }
      
      trimmedGeo = diff;
    }
  }

  if (trimmedGeo.geometry.type === 'MultiPolygon') {
     return { isValid: false, message: 'Complex Overlap: Shape split into multiple parts is not allowed.' };
  }

  const isModified = trimmedGeo !== processingPoly;
  
  const finalFeature: ExtendedFeature = {
    ...newFeature,
    geometry: trimmedGeo.geometry,
    properties: {
      ...newFeature.properties,
      shapeType: isModified && type === 'Circle' ? 'Polygon' : type
    }
  };

  return { isValid: true, trimmedFeature: finalFeature };
};

export const createFeature = (layer: any, type: ShapeType): ExtendedFeature => {
  const geojson = layer.toGeoJSON();
  const id = uuidv4();
  
  const feature: ExtendedFeature = {
    ...geojson,
    id,
    properties: {
      id,
      shapeType: type,
      createdAt: new Date().toISOString(),
    }
  };

  if (type === 'Circle') {
    const radius = layer.getRadius();
    feature.properties.radius = radius;
  }

  return feature;
};
EOF

# 11. src/context/GeoContext.tsx
cat > src/context/GeoContext.tsx << 'EOF'
import React, { createContext, useContext, useState, ReactNode } from 'react';
import { ExtendedFeature, ShapeType } from '../types';
import { APP_CONFIG } from '../config/appConfig';
import { validateAndTrimFeature } from '../utils/spatialUtils';

interface GeoContextType {
  features: ExtendedFeature[];
  addFeature: (feature: ExtendedFeature) => { success: boolean; message?: string };
  removeFeature: (id: string) => void;
  exportData: () => void;
  clearFeatures: () => void;
  counts: Record<ShapeType, number>;
}

const GeoContext = createContext<GeoContextType | undefined>(undefined);

export const GeoProvider = ({ children }: { children: ReactNode }) => {
  const [features, setFeatures] = useState<ExtendedFeature[]>([]);

  const counts = {
    Polygon: features.filter(f => f.properties.shapeType === 'Polygon').length,
    Rectangle: features.filter(f => f.properties.shapeType === 'Rectangle').length,
    Circle: features.filter(f => f.properties.shapeType === 'Circle').length,
    LineString: features.filter(f => f.properties.shapeType === 'LineString').length,
  };

  const addFeature = (rawFeature: ExtendedFeature) => {
    const type = rawFeature.properties.shapeType;

    if (counts[type] >= APP_CONFIG.maxShapes[type]) {
      return { success: false, message: `Limit reached for ${type} (Max: ${APP_CONFIG.maxShapes[type]})` };
    }

    const validation = validateAndTrimFeature(rawFeature, features);

    if (!validation.isValid) {
      return { success: false, message: validation.message };
    }

    if (validation.trimmedFeature) {
      setFeatures(prev => [...prev, validation.trimmedFeature!]);
      return { success: true };
    }
    
    return { success: false, message: "Unknown error during processing" };
  };

  const removeFeature = (id: string) => {
    setFeatures(prev => prev.filter(f => f.id !== id));
  };

  const clearFeatures = () => setFeatures([]);

  const exportData = () => {
    const collection = {
      type: "FeatureCollection",
      features: features
    };
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(collection, null, 2));
    const downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute("href", dataStr);
    downloadAnchorNode.setAttribute("download", "geo_features.json");
    document.body.appendChild(downloadAnchorNode);
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
  };

  return (
    <GeoContext.Provider value={{ features, addFeature, removeFeature, exportData, clearFeatures, counts }}>
      {children}
    </GeoContext.Provider>
  );
};

export const useGeo = () => {
  const context = useContext(GeoContext);
  if (!context) throw new Error("useGeo must be used within GeoProvider");
  return context;
};
EOF

# 12. src/components/MapWrapper.tsx
cat > src/components/MapWrapper.tsx << 'EOF'
import React, { useRef, useState } from 'react';
import { MapContainer, TileLayer, FeatureGroup } from 'react-leaflet';
import { EditControl } from "react-leaflet-draw";
import 'leaflet/dist/leaflet.css';
import 'leaflet-draw/dist/leaflet.draw.css';
import { APP_CONFIG } from '../config/appConfig';
import { useGeo } from '../context/GeoContext';
import { createFeature } from '../utils/spatialUtils';
import { ShapeType } from '../types';
import L from 'leaflet';
import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png';
import markerIcon from 'leaflet/dist/images/marker-icon.png';
import markerShadow from 'leaflet/dist/images/marker-shadow.png';

delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
});

const MapWrapper: React.FC = () => {
  const { addFeature, features } = useGeo();
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const featureGroupRef = useRef<any>(null);

  const onCreated = (e: any) => {
    const { layerType, layer } = e;
    
    let shapeType: ShapeType = 'Polygon';
    if (layerType === 'rectangle') shapeType = 'Rectangle';
    else if (layerType === 'circle') shapeType = 'Circle';
    else if (layerType === 'polyline') shapeType = 'LineString';
    else if (layerType === 'polygon') shapeType = 'Polygon';

    const newFeature = createFeature(layer, shapeType);
    const result = addFeature(newFeature);

    const container = featureGroupRef.current;
    if(container) container.removeLayer(layer);

    if (!result.success && result.message) {
      setErrorMsg(result.message);
      setTimeout(() => setErrorMsg(null), 4000);
    }
  };

  return (
    <div className="relative h-full w-full">
      {errorMsg && (
        <div className="absolute top-4 left-1/2 transform -translate-x-1/2 z-[1000] bg-red-600 text-white px-6 py-3 rounded-lg shadow-xl font-bold animate-pulse">
          ⚠️ {errorMsg}
        </div>
      )}
      
      <MapContainer 
        center={APP_CONFIG.map.center} 
        zoom={APP_CONFIG.map.zoom} 
        style={{ height: '100%', width: '100%' }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        
        <FeatureGroup ref={featureGroupRef}>
          <EditControl
            position="topright"
            onCreated={onCreated}
            draw={{
              rectangle: true,
              polygon: true,
              circle: true,
              polyline: true,
              circlemarker: false,
              marker: false,
            }}
            edit={{
              remove: false,
              edit: false
            }}
          />
          
          {features.map((f) => {
            if (f.properties.shapeType === 'Circle' && f.properties.radius) {
                return (
                    <L.Circle 
                        key={f.id}
                        center={[f.geometry.coordinates[1], f.geometry.coordinates[0]] as [number, number]}
                        radius={f.properties.radius}
                        pathOptions={{ color: 'blue', fillColor: 'blue', fillOpacity: 0.2 }}
                    />
                )
            }
            return (
               <L.GeoJSON 
                 key={f.id} 
                 data={f} 
                 style={() => ({
                   color: f.properties.shapeType === 'LineString' ? '#ff7800' : '#3388ff',
                   weight: 3
                 })}
               />
            );
          })}
        </FeatureGroup>
      </MapContainer>
    </div>
  );
};

export default MapWrapper;
EOF

# 13. src/components/Toolbar.tsx
cat > src/components/Toolbar.tsx << 'EOF'
import React from 'react';
import { useGeo } from '../context/GeoContext';
import { Trash2, Download, Layers } from 'lucide-react';

const Toolbar: React.FC = () => {
  const { features, removeFeature, exportData, counts } = useGeo();

  return (
    <div className="w-80 bg-white border-r border-gray-200 flex flex-col h-screen shadow-lg z-10">
      <div className="p-4 border-b border-gray-200 bg-gray-50">
        <h1 className="text-xl font-bold text-gray-800 flex items-center gap-2">
          <Layers size={24} /> Geo Editor
        </h1>
        <p className="text-sm text-gray-500 mt-1">Draw geometries with auto-trim.</p>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {features.length === 0 ? (
          <div className="text-center text-gray-400 mt-10">
            No shapes drawn yet. <br/> Use the map controls.
          </div>
        ) : (
          features.map((f) => (
            <div key={f.id} className="bg-white border border-gray-200 rounded-md p-3 shadow-sm hover:shadow-md transition-shadow flex justify-between items-center group">
              <div>
                <span className={`text-xs font-bold uppercase px-2 py-1 rounded-full 
                  ${f.properties.shapeType === 'LineString' ? 'bg-orange-100 text-orange-800' : 'bg-blue-100 text-blue-800'}`}>
                  {f.properties.shapeType}
                </span>
                <div className="text-xs text-gray-400 mt-1 font-mono">
                  {f.id.slice(0, 8)}...
                </div>
              </div>
              <button
                onClick={() => removeFeature(f.id)}
                className="text-gray-400 hover:text-red-600 p-2 hover:bg-red-50 rounded-full transition-colors"
                title="Delete Feature"
              >
                <Trash2 size={18} />
              </button>
            </div>
          ))
        )}
      </div>

      <div className="p-4 border-t border-gray-200 bg-gray-50">
        <div className="text-xs text-gray-500 mb-3 grid grid-cols-2 gap-2">
          <div>Polys: {counts.Polygon}</div>
          <div>Rects: {counts.Rectangle}</div>
          <div>Circles: {counts.Circle}</div>
          <div>Lines: {counts.LineString}</div>
        </div>
        <button
          onClick={exportData}
          className="w-full flex items-center justify-center gap-2 bg-black text-white py-2 px-4 rounded-md hover:bg-gray-800 transition-colors disabled:opacity-50"
          disabled={features.length === 0}
        >
          <Download size={18} /> Export GeoJSON
        </button>
      </div>
    </div>
  );
};

export default Toolbar;
EOF

# 14. src/App.tsx
cat > src/App.tsx << 'EOF'
import React from 'react';
import MapWrapper from './components/MapWrapper';
import Toolbar from './components/Toolbar';
import { GeoProvider } from './context/GeoContext';

function App() {
  return (
    <GeoProvider>
      <div className="flex h-screen w-screen overflow-hidden bg-gray-100">
        <Toolbar />
        <div className="flex-1 relative">
          <MapWrapper />
        </div>
      </div>
    </GeoProvider>
  );
}

export default App;
EOF

# 15. src/main.tsx
cat > src/main.tsx << 'EOF'
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.tsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
EOF

# 16. src/index.css
cat > src/index.css << 'EOF'
@tailwind base;
@tailwind components;
@tailwind utilities;

.leaflet-pane {
  z-index: 0 !important;
}
.leaflet-control-container .leaflet-top,
.leaflet-control-container .leaflet-bottom {
  z-index: 1000 !important;
}
EOF

# Installation and Run
echo "Installing dependencies..."
npm install

echo "Starting development server..."
npm run dev