import React, { useRef } from 'react';
import { MapContainer, TileLayer, FeatureGroup } from 'react-leaflet';
import { EditControl } from "react-leaflet-draw";
import { v4 as uuidv4 } from 'uuid';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import 'leaflet-draw/dist/leaflet.draw.css';

import { useGeo } from '../context/GeoContext';
import { APP_CONFIG } from '../config/appConfig';
import { ExtendedFeature, ShapeType } from '../types';

// Fix Leaflet marker icons
// @ts-ignore
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const MapComponent: React.FC = () => {
  const { addFeature, features } = useGeo();
  const featureGroupRef = useRef<L.FeatureGroup>(null);

  const _onCreated = (e: any) => {
    const layer = e.layer;
    const type = e.layerType;

    if (featureGroupRef.current) {
      featureGroupRef.current.removeLayer(layer);
    }

    const id = uuidv4();
    let geoJSON = layer.toGeoJSON();
    
    geoJSON.id = id;
    geoJSON.properties = {
      id: id,
      shapeType: mapDrawTypeToShapeType(type),
      createdAt: new Date().toISOString(),
    };

    if (type === 'circle') {
       geoJSON.properties.radius = layer.getRadius();
    }

    addFeature(geoJSON as ExtendedFeature);
  };

  const mapDrawTypeToShapeType = (type: string): ShapeType => {
    switch (type) {
      case 'polygon': return 'Polygon';
      case 'rectangle': return 'Rectangle';
      case 'circle': return 'Circle';
      case 'polyline': return 'LineString';
      default: return 'Polygon';
    }
  };

  return (
    <MapContainer 
      center={APP_CONFIG.map.center} 
      zoom={APP_CONFIG.map.zoom} 
      style={{ height: "100%", width: "100%" }}
    >
      <TileLayer
        attribution={APP_CONFIG.map.attribution}
        url={APP_CONFIG.map.tileLayer}
      />
      
      <FeatureGroup ref={featureGroupRef}>
        <EditControl
          position="topright"
          onCreated={_onCreated}
          draw={{
            marker: false,
            circlemarker: false,
            polyline: { shapeOptions: { color: 'blue' } },
            polygon: { shapeOptions: { color: 'green' } },
            rectangle: { shapeOptions: { color: 'green' } },
            circle: { shapeOptions: { color: 'red' } },
          }}
          edit={{ edit: false, remove: false }}
        />
      </FeatureGroup>

      {features.map((f) => (
        <React.Fragment key={f.id}>
           {f.properties.shapeType === 'Circle' && f.geometry.type === 'Point' ? (
             <L.Circle 
                center={[f.geometry.coordinates[1], f.geometry.coordinates[0]]}
                radius={f.properties.radius}
                pathOptions={{ color: 'red', fillColor: 'red', fillOpacity: 0.2 }}
             />
           ) : (
             <L.GeoJSON 
                data={f} 
                style={() => ({
                   color: f.properties.shapeType === 'LineString' ? 'blue' : 'green'
                })}
             />
           )}
        </React.Fragment>
      ))}
    </MapContainer>
  );
};

export default MapComponent;