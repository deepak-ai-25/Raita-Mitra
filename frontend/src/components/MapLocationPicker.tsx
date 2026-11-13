import React, { useState, useEffect, useRef } from 'react';
import L from 'leaflet';
import { Search, MapPin, Check, X, Loader2, AlertCircle, Compass } from 'lucide-react';
import { Language } from '../types';
import { translations } from '../i18n/translations';
import {
  reverseGeocodeLocation,
  matchKarnatakaDistrict,
  resolveNearestKarnatakaDistrict,
} from '../utils/karnatakaGeo';

// Configure Leaflet marker assets
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

export interface SelectedLocationData {
  state: string;
  district: string;
  taluk: string;
  village: string;
  latitude: number;
  longitude: number;
  displayName?: string;
}

interface MapLocationPickerProps {
  language: Language;
  initialLat?: number;
  initialLon?: number;
  initialState?: string;
  initialDistrict?: string;
  initialTaluk?: string;
  initialVillage?: string;
  onConfirm: (loc: SelectedLocationData) => void;
  onClose: () => void;
}

export const MapLocationPicker: React.FC<MapLocationPickerProps> = ({
  language,
  initialLat = 12.5218,
  initialLon = 76.8951,
  initialState = 'Karnataka',
  initialDistrict = 'Mandya',
  initialTaluk = '',
  initialVillage = '',
  onConfirm,
  onClose,
}) => {
  const t = translations[language];

  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const markerRef = useRef<L.Marker | null>(null);

  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [isGeocoding, setIsGeocoding] = useState(false);

  const [coords, setCoords] = useState<{ lat: number; lon: number }>({
    lat: initialLat,
    lon: initialLon,
  });

  const [stateVal, setStateVal] = useState(initialState);
  const [districtVal, setDistrictVal] = useState(
    matchKarnatakaDistrict(initialDistrict) || initialDistrict
  );
  const [talukVal, setTalukVal] = useState(initialTaluk);
  const [villageVal, setVillageVal] = useState(initialVillage);
  const [displayName, setDisplayName] = useState('');

  // Reverse geocode a latitude & longitude
  const reverseGeocode = async (lat: number, lon: number) => {
    setIsGeocoding(true);
    try {
      const geo = await reverseGeocodeLocation(lat, lon);
      setStateVal(geo.state);
      setDistrictVal(geo.district);
      if (geo.taluk) setTalukVal(geo.taluk);
      if (geo.village) setVillageVal(geo.village);
      if (geo.displayName) setDisplayName(geo.displayName);

      if (markerRef.current) {
        const label = geo.village ? `${geo.village}, ${geo.district}` : geo.district;
        markerRef.current
          .bindPopup(
            `<b>${label}</b><br/><span style="color:#15803d;font-weight:600;font-size:12px;">District: ${geo.district}</span>`
          )
          .openPopup();
      }
    } catch (e) {
      console.warn('Reverse geocoding error:', e);
      const fallback = resolveNearestKarnatakaDistrict(lat, lon);
      setDistrictVal(fallback);
    } finally {
      setIsGeocoding(false);
    }
  };

  // Initialize Map
  useEffect(() => {
    if (!mapContainerRef.current) return;

    const startLat = coords.lat || 12.5218;
    const startLon = coords.lon || 76.8951;

    const map = L.map(mapContainerRef.current).setView([startLat, startLon], 13);
    mapInstanceRef.current = map;

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
      maxZoom: 19,
    }).addTo(map);

    const marker = L.marker([startLat, startLon], { draggable: true }).addTo(map);
    markerRef.current = marker;

    marker.on('dragend', (e) => {
      const position = e.target.getLatLng();
      setCoords({ lat: position.lat, lon: position.lng });
      reverseGeocode(position.lat, position.lng);
    });

    map.on('click', (e: L.LeafletMouseEvent) => {
      marker.setLatLng(e.latlng);
      setCoords({ lat: e.latlng.lat, lon: e.latlng.lng });
      reverseGeocode(e.latlng.lat, e.latlng.lng);
    });

    // Initial reverse geocode if no taluk/village
    if (!initialTaluk && !initialVillage) {
      reverseGeocode(startLat, startLon);
    }

    // Force map relayout
    setTimeout(() => {
      map.invalidateSize();
    }, 200);

    return () => {
      map.remove();
      mapInstanceRef.current = null;
    };
  }, []);

  // Handle Search submit
  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;

    setIsSearching(true);
    setSearchResults([]);
    try {
      const res = await fetch(
        `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(
          searchQuery
        )}&format=json&addressdetails=1&countrycodes=in&limit=5`
      );
      if (res.ok) {
        const data = await res.json();
        setSearchResults(data);
      }
    } catch (e) {
      console.error('Search error:', e);
    } finally {
      setIsSearching(false);
    }
  };

  const handleSelectSearchResult = (result: any) => {
    const lat = parseFloat(result.lat);
    const lon = parseFloat(result.lon);
    setCoords({ lat, lon });

    if (mapInstanceRef.current && markerRef.current) {
      mapInstanceRef.current.setView([lat, lon], 14);
      markerRef.current.setLatLng([lat, lon]);
    }

    const addr = result.address || {};
    const matchedDistrict =
      matchKarnatakaDistrict(addr.state_district) ||
      matchKarnatakaDistrict(addr.district) ||
      matchKarnatakaDistrict(addr.county) ||
      matchKarnatakaDistrict(addr.city || addr.town) ||
      matchKarnatakaDistrict(result.display_name) ||
      resolveNearestKarnatakaDistrict(lat, lon);

    let taluk = addr.subdistrict || addr.tehsil || addr.county || addr.town || '';
    taluk = taluk
      .replace(/ taluku/gi, '')
      .replace(/ taluk/gi, '')
      .replace(/ taluka/gi, '')
      .replace(/ ತಾಲ್ಲೂಕು/gi, '')
      .replace(/ ತಾಲೂಕು/gi, '')
      .trim();

    const village =
      addr.village || addr.hamlet || addr.suburb || addr.neighbourhood || addr.town || addr.city || '';

    setStateVal(addr.state || stateVal || 'Karnataka');
    setDistrictVal(matchedDistrict);
    setTalukVal(taluk);
    setVillageVal(village);
    setDisplayName(result.display_name || '');

    if (markerRef.current) {
      const label = village ? `${village}, ${matchedDistrict}` : matchedDistrict;
      markerRef.current
        .bindPopup(
          `<b>${label}</b><br/><span style="color:#15803d;font-weight:600;font-size:12px;">District: ${matchedDistrict}</span>`
        )
        .openPopup();
    }

    setSearchResults([]);
  };

  const handleConfirm = () => {
    onConfirm({
      state: stateVal || 'Karnataka',
      district: districtVal || 'Mandya',
      taluk: talukVal,
      village: villageVal,
      latitude: coords.lat,
      longitude: coords.lon,
      displayName,
    });
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-4 bg-black/60 backdrop-blur-xs">
      <div className="bg-white w-full max-w-4xl rounded-2xl shadow-2xl flex flex-col max-h-[92vh] overflow-hidden border border-stone-200 animate-in fade-in zoom-in-95 duration-150">
        {/* Header */}
        <div className="px-5 py-4 bg-gradient-to-r from-krishi-800 to-krishi-700 text-white flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Compass className="w-5 h-5 text-krishi-200" />
            <h3 className="font-bold text-base sm:text-lg">
              {t.profile.selectLocationOnMap || 'Select Farm Location on Map'}
            </h3>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-lg hover:bg-white/20 transition text-krishi-100"
            title="Close"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Search Bar */}
        <div className="p-3 sm:p-4 border-b border-stone-200 bg-stone-50">
          <form onSubmit={handleSearch} className="relative flex items-center gap-2">
            <div className="relative flex-1">
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={
                  t.profile.searchPlace || 'Search village, town, or place in Karnataka (e.g., Shivalli, Mandya)...'
                }
                className="w-full pl-9 pr-3 py-2 bg-white border border-stone-300 rounded-xl text-xs sm:text-sm shadow-2xs focus:outline-none focus:ring-2 focus:ring-krishi-500"
              />
              <Search className="w-4 h-4 absolute left-3 top-2.5 text-stone-400" />
            </div>
            <button
              type="submit"
              disabled={isSearching}
              className="bg-krishi-700 hover:bg-krishi-800 text-white px-4 py-2 rounded-xl text-xs sm:text-sm font-semibold transition flex items-center space-x-1.5 shadow-2xs shrink-0"
            >
              {isSearching ? <Loader2 className="w-4 h-4 animate-spin" /> : <span>Search</span>}
            </button>
          </form>

          {/* Search Dropdown Results */}
          {searchResults.length > 0 && (
            <div className="mt-2 bg-white border border-stone-200 rounded-xl shadow-lg max-h-48 overflow-y-auto divide-y divide-stone-100">
              {searchResults.map((item, idx) => (
                <button
                  key={idx}
                  onClick={() => handleSelectSearchResult(item)}
                  type="button"
                  className="w-full text-left px-3 py-2 text-xs hover:bg-krishi-50 transition flex items-start space-x-2 text-stone-700"
                >
                  <MapPin className="w-3.5 h-3.5 text-krishi-600 shrink-0 mt-0.5" />
                  <span className="line-clamp-2">{item.display_name}</span>
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Map Container */}
        <div className="relative w-full" style={{ height: '360px', minHeight: '360px' }}>
          <div ref={mapContainerRef} style={{ height: '100%', width: '100%' }} className="w-full h-full z-0" />
          {isGeocoding && (
            <div className="absolute top-3 right-3 z-10 bg-white/95 px-3 py-1.5 rounded-lg shadow-md border border-stone-200 text-xs flex items-center space-x-1.5 text-stone-700">
              <Loader2 className="w-3.5 h-3.5 text-krishi-600 animate-spin" />
              <span>Fetching details...</span>
            </div>
          )}
        </div>

        {/* Location Review & Confirmation Section */}
        <div className="p-4 bg-stone-50 border-t border-stone-200 space-y-3">
          <div className="flex items-center space-x-1.5 text-xs text-stone-500">
            <AlertCircle className="w-3.5 h-3.5 text-amber-600 shrink-0" />
            <span>
              {t.profile.manualCorrectionNote ||
                'If village or taluk is missing or inaccurate, please correct it manually. Never invent details.'}
            </span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
            <div>
              <label className="block text-[11px] font-semibold text-stone-600 mb-0.5">
                {t.profile.state || 'State'}
              </label>
              <input
                type="text"
                value={stateVal}
                onChange={(e) => setStateVal(e.target.value)}
                className="w-full px-2.5 py-1.5 bg-white border border-stone-300 rounded-lg text-xs"
              />
            </div>
            <div>
              <label className="block text-[11px] font-semibold text-stone-600 mb-0.5">
                {t.profile.district || 'District'}
              </label>
              <input
                type="text"
                value={districtVal}
                onChange={(e) => setDistrictVal(e.target.value)}
                className="w-full px-2.5 py-1.5 bg-white border border-stone-300 rounded-lg text-xs"
              />
            </div>
            <div>
              <label className="block text-[11px] font-semibold text-stone-600 mb-0.5">
                {t.profile.taluk || 'Taluk / Tehsil'}
              </label>
              <input
                type="text"
                value={talukVal}
                onChange={(e) => setTalukVal(e.target.value)}
                placeholder="Enter taluk"
                className="w-full px-2.5 py-1.5 bg-white border border-stone-300 rounded-lg text-xs"
              />
            </div>
            <div>
              <label className="block text-[11px] font-semibold text-stone-600 mb-0.5">
                {t.profile.village || 'Village'}
              </label>
              <input
                type="text"
                value={villageVal}
                onChange={(e) => setVillageVal(e.target.value)}
                placeholder="Enter village"
                className="w-full px-2.5 py-1.5 bg-white border border-stone-300 rounded-lg text-xs"
              />
            </div>
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center justify-between pt-1 gap-2">
            <div className="text-[11px] text-stone-500 truncate">
              📍 Lat: <span className="font-mono font-medium text-stone-700">{coords.lat.toFixed(4)}</span>, Lon:{' '}
              <span className="font-mono font-medium text-stone-700">{coords.lon.toFixed(4)}</span>
            </div>

            <div className="flex items-center space-x-2 justify-end">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 border border-stone-300 text-stone-700 hover:bg-stone-100 rounded-xl text-xs font-semibold transition"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleConfirm}
                className="flex items-center space-x-1.5 bg-krishi-700 hover:bg-krishi-800 text-white px-5 py-2 rounded-xl text-xs font-bold transition shadow-xs"
              >
                <Check className="w-3.5 h-3.5" />
                <span>{t.profile.confirmLocation || 'Confirm Location'}</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
