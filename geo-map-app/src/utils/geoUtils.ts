import * as turf from '@turf/turf';
import { ExtendedFeature } from '../types';

export const processPolygonOverlap = (
  newFeature: ExtendedFeature,
  existingFeatures: ExtendedFeature[]
): { valid: boolean; processedFeature?: ExtendedFeature; error?: string } => {
  
  if (newFeature.properties.shapeType === 'LineString') {
    return { valid: true, processedFeature: newFeature };
  }

  let currentPoly = newFeature;
  // Convert Circle to Polygon for validation if needed
  if (newFeature.geometry.type === 'Point' && newFeature.properties.radius) {
     const options = { steps: 64, units: 'meters' as const };
     currentPoly = turf.circle(newFeature.geometry.coordinates, newFeature.properties.radius, options) as ExtendedFeature;
     currentPoly.id = newFeature.id;
     currentPoly.properties = { ...newFeature.properties };
  }

  const polygonalFeatures = existingFeatures.filter(
    (f) => f.properties.shapeType !== 'LineString'
  );

  for (const existing of polygonalFeatures) {
    let existingPoly = existing;
    
    if (existing.geometry.type === 'Point' && existing.properties.radius) {
         existingPoly = turf.circle(existing.geometry.coordinates, existing.properties.radius, { steps: 64, units: 'meters' }) as ExtendedFeature;
    }

    try {
      if (turf.booleanContains(currentPoly, existingPoly)) {
        return { valid: false, error: 'New shape fully encloses an existing shape.' };
      }
      
      if (turf.booleanContains(existingPoly, currentPoly)) {
         return { valid: false, error: 'New shape is inside an existing shape.' };
      }

      const intersection = turf.intersect(currentPoly as any, existingPoly as any);
      if (intersection) {
        const difference = turf.difference(currentPoly as any, existingPoly as any);
        
        if (!difference) {
          return { valid: false, error: 'Shape completely overlaps and was removed.' };
        }
        
        currentPoly = {
          ...currentPoly,
          geometry: difference.geometry,
        } as ExtendedFeature;
      }
    } catch (e) {
      console.warn("Turf calculation error", e);
    }
  }

  if (!currentPoly.geometry) return { valid: false, error: 'Invalid geometry after trimming.' };

  return { valid: true, processedFeature: currentPoly };
};