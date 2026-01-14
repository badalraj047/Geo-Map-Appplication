export const APP_CONFIG = {
  limits: {
    Polygon: 5,
    Rectangle: 5,
    Circle: 5,
    LineString: 10,
  },
  map: {
    center: [51.505, -0.09] as [number, number],
    zoom: 13,
    tileLayer: 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
    attribution: '&copy; OpenStreetMap contributors',
  },
};