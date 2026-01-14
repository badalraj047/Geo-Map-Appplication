import React, { createContext, useContext, useState } from 'react';
import { ExtendedFeature, GeoContextType } from '../types';
import { APP_CONFIG } from '../config/appConfig';
import { processPolygonOverlap } from '../utils/geoUtils';

const GeoContext = createContext<GeoContextType | undefined>(undefined);

export const GeoProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [features, setFeatures] = useState<ExtendedFeature[]>([]);
  const [error, setError] = useState<string | null>(null);

  const addFeature = (feature: ExtendedFeature) => {
    const type = feature.properties.shapeType;
    
    const currentCount = features.filter((f) => f.properties.shapeType === type).length;
    // @ts-ignore
    const limit = APP_CONFIG.limits[type] || 5;

    if (currentCount >= limit) {
      const msg = `Limit reached for ${type} (Max: ${limit})`;
      setError(msg);
      return { success: false, message: msg };
    }

    const result = processPolygonOverlap(feature, features);
    
    if (!result.valid) {
      setError(result.error || 'Invalid overlap');
      return { success: false, message: result.error };
    }

    if (result.processedFeature) {
        setFeatures((prev) => [...prev, result.processedFeature!]);
        setError(null);
        return { success: true };
    }
    
    return { success: false, message: 'Unknown error' };
  };

  const removeFeature = (id: string) => {
    setFeatures((prev) => prev.filter((f) => f.id !== id));
  };

  const clearAll = () => setFeatures([]);

  const exportGeoJSON = () => {
    const collection = {
      type: 'FeatureCollection',
      features: features,
    };
    const dataStr = 'data:text/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(collection));
    const downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute('href', dataStr);
    downloadAnchorNode.setAttribute('download', 'features.json');
    document.body.appendChild(downloadAnchorNode);
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
  };

  return (
    <GeoContext.Provider value={{ features, addFeature, removeFeature, clearAll, exportGeoJSON, error, setError }}>
      {children}
    </GeoContext.Provider>
  );
};

export const useGeo = () => {
  const context = useContext(GeoContext);
  if (!context) throw new Error('useGeo must be used within a GeoProvider');
  return context;
};