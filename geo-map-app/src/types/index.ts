import { Feature, Geometry } from 'geojson';

export type ShapeType = 'Polygon' | 'Rectangle' | 'Circle' | 'LineString';

export interface ExtendedFeature extends Feature<Geometry> {
  id: string;
  properties: {
    id: string;
    shapeType: ShapeType;
    createdAt: string;
    radius?: number; // Specific for Circle reconstruction
    [key: string]: any;
  };
}

export interface GeoContextType {
  features: ExtendedFeature[];
  addFeature: (feature: ExtendedFeature) => { success: boolean; message?: string };
  removeFeature: (id: string) => void;
  clearAll: () => void;
  exportGeoJSON: () => void;
  error: string | null;
  setError: (msg: string | null) => void;
}