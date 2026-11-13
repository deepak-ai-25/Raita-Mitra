import React, { useState, useEffect, useRef } from 'react';
import L from 'leaflet';
import {
  User,
  MapPin,
  Layers,
  Droplets,
  Calendar,
  Save,
  CheckCircle,
  Compass,
  Search,
  Loader2,
  AlertCircle
} from 'lucide-react';
import { Language, FarmerProfile } from '../types';
import { translations } from '../i18n/translations';
import { getFarmerProfile, saveFarmerProfile, getStoredUser } from '../services/api';
import {
  KARNATAKA_DISTRICTS,
  matchKarnatakaDistrict,
  resolveNearestKarnatakaDistrict,
  reverseGeocodeLocation,
  getCommonCropsForDistrict,
} from '../utils/karnatakaGeo';

// Configure Leaflet marker icons
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

interface ProfileViewProps {
  language: Language;
  currentUser?: any;
  onProfileUpdated?: (updatedProfile: FarmerProfile) => void;
}

export const ProfileView: React.FC<ProfileViewProps> = ({
  language,
  currentUser,
  onProfileUpdated,
}) => {
  const t = translations[language];

  const [fullName, setFullName] = useState(currentUser?.full_name || '');
  const [profile, setProfile] = useState<FarmerProfile>({
    full_name: currentUser?.full_name || '',
    farm_name: 'Annapurna Farm',
    state: 'Karnataka',
    district: 'Mandya',
    taluk: 'Pandavapura',
    village: 'Shivalli',
    latitude: 12.5218,
    longitude: 76.8951,
    farm_size: 3.5,
    farm_size_unit: 'Acres',
    irrigation_available: true,
    irrigation_type: 'Borewell Drip',
    water_source: 'Borewell',
    farming_season: 'Kharif',
    farming_type: 'Conventional',
    budget_range: 'Medium',
    current_crops: getCommonCropsForDistrict('Mandya'),
    previous_crops: ['Paddy'],
  });

  const [isLoading, setIsLoading] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  // Map state
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const markerRef = useRef<L.Marker | null>(null);

  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [isGeocoding, setIsGeocoding] = useState(false);

  // Load existing profile from backend
  useEffect(() => {
    getFarmerProfile().then((data) => {
      if (data) {
        const canonicalDistrict =
          matchKarnatakaDistrict(data.district) || data.district || 'Mandya';
        const crops =
          data.current_crops && data.current_crops.length > 0
            ? data.current_crops
            : getCommonCropsForDistrict(canonicalDistrict);
        setProfile({
          ...data,
          district: canonicalDistrict,
          current_crops: crops,
        });
        if (data.full_name) {
          setFullName(data.full_name);
        } else if (currentUser?.full_name) {
          setFullName(currentUser.full_name);
        }

        // Move map to loaded coordinates
        if (data.latitude && data.longitude && mapInstanceRef.current && markerRef.current) {
          mapInstanceRef.current.setView([data.latitude, data.longitude], 13);
          markerRef.current.setLatLng([data.latitude, data.longitude]);
          markerRef.current
            .bindPopup(
              `<b>${data.village || canonicalDistrict}</b><br/><span style="color:#15803d;font-size:12px;">District: ${canonicalDistrict}</span><br/><span style="color:#78350f;font-size:11px;">Crops: ${crops.slice(0, 3).join(', ')}</span>`
            )
            .openPopup();
        }
      }
    });
  }, [currentUser]);

  // Reverse geocode latitude & longitude using robust Karnataka geo-engine
  const reverseGeocode = async (lat: number, lon: number) => {
    setIsGeocoding(true);
    try {
      const geo = await reverseGeocodeLocation(lat, lon);
      const districtCrops = getCommonCropsForDistrict(geo.district);
      setProfile((prev) => ({
        ...prev,
        state: geo.state,
        district: geo.district,
        taluk: geo.taluk || prev.taluk,
        village: geo.village || prev.village,
        latitude: lat,
        longitude: lon,
        current_crops: districtCrops,
      }));

      if (markerRef.current) {
        const label = geo.village ? `${geo.village}, ${geo.district}` : geo.district;
        markerRef.current
          .bindPopup(
            `<b>${label}</b><br/><span style="color:#15803d;font-weight:600;font-size:12px;">District: ${geo.district}</span><br/><span style="color:#78350f;font-size:11px;">Crops: ${districtCrops.slice(0, 3).join(', ')}</span>`
          )
          .openPopup();
      }
    } catch (e) {
      console.warn('Reverse geocoding error:', e);
      const fallbackDistrict = resolveNearestKarnatakaDistrict(lat, lon);
      const fallbackCrops = getCommonCropsForDistrict(fallbackDistrict);
      setProfile((prev) => ({
        ...prev,
        district: fallbackDistrict,
        latitude: lat,
        longitude: lon,
        current_crops: fallbackCrops,
      }));
    } finally {
      setIsGeocoding(false);
    }
  };

  // Initialize Interactive Leaflet Map directly inside the Farm Location section
  useEffect(() => {
    if (!mapContainerRef.current) return;
    if (mapInstanceRef.current) return; // Prevent duplicate init

    const startLat = profile.latitude || 12.5218;
    const startLon = profile.longitude || 76.8951;

    const map = L.map(mapContainerRef.current, {
      center: [startLat, startLon],
      zoom: 13,
      scrollWheelZoom: true,
    });
    mapInstanceRef.current = map;

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
      maxZoom: 19,
    }).addTo(map);

    const initialLabel = profile.village ? `${profile.village}, ${profile.district}` : profile.district;
    const marker = L.marker([startLat, startLon], { draggable: true })
      .addTo(map)
      .bindPopup(`<b>${initialLabel}</b><br/><span style="color:#15803d;font-size:12px;">District: ${profile.district}</span>`);
    markerRef.current = marker;

    marker.on('dragend', (e) => {
      const pos = e.target.getLatLng();
      setProfile((prev) => ({ ...prev, latitude: pos.lat, longitude: pos.lng }));
      reverseGeocode(pos.lat, pos.lng);
    });

    map.on('click', (e: L.LeafletMouseEvent) => {
      marker.setLatLng(e.latlng);
      setProfile((prev) => ({ ...prev, latitude: e.latlng.lat, longitude: e.latlng.lng }));
      reverseGeocode(e.latlng.lat, e.latlng.lng);
    });

    // Invalidate size to guarantee tiles render properly
    setTimeout(() => {
      map.invalidateSize();
    }, 300);

    return () => {
      map.remove();
      mapInstanceRef.current = null;
      markerRef.current = null;
    };
  }, []);

  // Map search handler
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

    if (mapInstanceRef.current && markerRef.current) {
      mapInstanceRef.current.setView([lat, lon], 14);
      markerRef.current.setLatLng([lat, lon]);
    }

    const addr = result.address || {};
    const foundDistrict =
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
      addr.village ||
      addr.hamlet ||
      addr.suburb ||
      addr.neighbourhood ||
      addr.town ||
      addr.city ||
      '';

    const newCrops = getCommonCropsForDistrict(foundDistrict);

    setProfile((prev) => ({
      ...prev,
      state: addr.state || prev.state || 'Karnataka',
      district: foundDistrict,
      taluk: taluk || prev.taluk,
      village: village || prev.village,
      latitude: lat,
      longitude: lon,
      current_crops: newCrops,
    }));

    if (markerRef.current) {
      const label = village ? `${village}, ${foundDistrict}` : foundDistrict;
      markerRef.current
        .bindPopup(
          `<b>${label}</b><br/><span style="color:#15803d;font-weight:600;font-size:12px;">District: ${foundDistrict}</span><br/><span style="color:#78350f;font-size:11px;">Crops: ${newCrops.slice(0, 3).join(', ')}</span>`
        )
        .openPopup();
    }

    setSearchResults([]);
    setSearchQuery('');
  };

  const commonDistrictCrops = getCommonCropsForDistrict(profile.district);

  const toggleCrop = (cropName: string) => {
    const isSelected = profile.current_crops.some(
      (c) =>
        c.toLowerCase() === cropName.toLowerCase() ||
        cropName.toLowerCase().includes(c.toLowerCase()) ||
        c.toLowerCase().includes(cropName.toLowerCase())
    );
    let updated: string[];
    if (isSelected) {
      updated = profile.current_crops.filter(
        (c) =>
          c.toLowerCase() !== cropName.toLowerCase() &&
          !cropName.toLowerCase().includes(c.toLowerCase()) &&
          !c.toLowerCase().includes(cropName.toLowerCase())
      );
    } else {
      updated = [...profile.current_crops, cropName];
    }
    setProfile({
      ...profile,
      current_crops: updated,
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setSaveSuccess(false);
    try {
      const toSave: FarmerProfile = {
        ...profile,
        full_name: fullName.trim(),
      };
      const updated = await saveFarmerProfile(toSave);
      setProfile(updated);

      // Update stored user in localStorage so top Navbar and Widgets update immediately
      const stored = getStoredUser();
      if (stored) {
        const updatedUser = {
          ...stored,
          full_name: fullName.trim() || stored.full_name,
          district: updated.district,
          state: updated.state,
          latitude: updated.latitude,
          longitude: updated.longitude,
        };
        localStorage.setItem('krishi_mitra_user', JSON.stringify(updatedUser));
      }

      if (onProfileUpdated) {
        onProfileUpdated(updated);
      }

      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 4000);
    } catch (err) {
      alert('Failed to save profile. Saved to offline storage.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-white p-6 rounded-2xl border border-stone-200 shadow-sm flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-12 h-12 rounded-xl bg-krishi-100 flex items-center justify-center text-krishi-800">
            <User className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-stone-900">{t.profile.title}</h2>
            <p className="text-sm text-stone-500">{t.profile.subtitle}</p>
          </div>
        </div>
      </div>

      {saveSuccess && (
        <div className="bg-emerald-50 border border-emerald-200 text-emerald-800 px-4 py-3 rounded-xl flex items-center space-x-2 text-sm font-medium animate-in fade-in duration-200">
          <CheckCircle className="w-5 h-5 text-emerald-600 shrink-0" />
          <span>{t.profile.savedMsg}</span>
        </div>
      )}

      {/* Profile Form */}
      <form onSubmit={handleSubmit} className="bg-white p-6 sm:p-8 rounded-2xl border border-stone-200 shadow-sm space-y-6">
        {/* Section 0: Farmer Identity */}
        <div>
          <h3 className="text-sm font-semibold text-krishi-900 uppercase tracking-wider mb-4 flex items-center">
            <User className="w-4 h-4 mr-1.5 text-krishi-600" />
            {language === 'kn' ? 'ರೈತರ ವಿವರ (Farmer Details)' : 'Farmer Details'}
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-stone-600 mb-1">
                {t.profile.fullName || 'Farmer Name'}
              </label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Enter farmer full name"
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm font-medium focus:bg-white focus:ring-2 focus:ring-krishi-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-stone-600 mb-1">{t.profile.farmName}</label>
              <input
                type="text"
                value={profile.farm_name}
                onChange={(e) => setProfile({ ...profile, farm_name: e.target.value })}
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm"
              />
            </div>
          </div>
        </div>

        {/* Section 1: Farm Location & Embedded Interactive Map */}
        <div className="pt-4 border-t border-stone-100">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-3">
            <h3 className="text-sm font-semibold text-krishi-900 uppercase tracking-wider flex items-center">
              <MapPin className="w-4 h-4 mr-1.5 text-krishi-600" />
              {language === 'kn' ? 'ಜಮೀನಿನ ಸ್ಥಳ ಮತ್ತು ನಕ್ಷೆ (Farm Location & Map)' : 'Farm Location & Interactive Map'}
            </h3>
            {profile.latitude && profile.longitude && (
              <span className="text-xs text-krishi-800 bg-krishi-50 px-3 py-1 rounded-lg border border-krishi-200 self-start sm:self-auto">
                📍 Lat: <strong className="font-mono">{profile.latitude.toFixed(4)}° N</strong>, Lon:{' '}
                <strong className="font-mono">{profile.longitude.toFixed(4)}° E</strong>
              </span>
            )}
          </div>

          {/* Place Search Input */}
          <div className="relative mb-3">
            <form onSubmit={handleSearch} className="flex gap-2">
              <div className="relative flex-1">
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder={
                    language === 'kn'
                      ? 'ನಕ್ಷೆಯಲ್ಲಿ ಊರು, ಗ್ರಾಮ ಅಥವಾ ಸ್ಥಳ ಹುಡುಕಿ (ಉದಾ: Shivalli, Mandya)...'
                      : 'Search village, town, or place in Karnataka (e.g., Shivalli, Mandya)...'
                  }
                  className="w-full pl-9 pr-3 py-2 bg-stone-50 border border-stone-300 rounded-xl text-xs sm:text-sm focus:bg-white focus:ring-2 focus:ring-krishi-500"
                />
                <Search className="w-4 h-4 absolute left-3 top-2.5 text-stone-400" />
              </div>
              <button
                type="submit"
                disabled={isSearching}
                className="bg-krishi-700 hover:bg-krishi-800 text-white px-4 py-2 rounded-xl text-xs font-semibold transition flex items-center space-x-1 shrink-0"
              >
                {isSearching ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <span>{language === 'kn' ? 'ಹುಡುಕಿ' : 'Search'}</span>}
              </button>
            </form>

            {/* Search Dropdown Results */}
            {searchResults.length > 0 && (
              <div className="absolute left-0 right-0 top-full mt-1 bg-white border border-stone-200 rounded-xl shadow-lg z-20 max-h-48 overflow-y-auto divide-y divide-stone-100">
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

          {/* Embedded Interactive Leaflet Map (Guaranteed explicit pixel height and full rendering) */}
          <div className="relative mb-3">
            <div
              ref={mapContainerRef}
              style={{ height: '360px', width: '100%', minHeight: '340px', borderRadius: '1rem' }}
              className="border border-stone-300 shadow-xs z-0 overflow-hidden"
            />
            {isGeocoding && (
              <div className="absolute top-3 right-3 z-10 bg-white/95 px-3 py-1.5 rounded-lg shadow-md border border-stone-200 text-xs flex items-center space-x-1.5 text-stone-700">
                <Loader2 className="w-3.5 h-3.5 text-krishi-600 animate-spin" />
                <span>{language === 'kn' ? 'ವಿಳಾಸ ಪಡೆಯಲಾಗುತ್ತಿದೆ...' : 'Fetching address details...'}</span>
              </div>
            )}
          </div>

          <div className="flex items-center space-x-1.5 text-xs text-stone-500 mb-4">
            <Compass className="w-4 h-4 text-krishi-600 shrink-0" />
            <span>
              {language === 'kn'
                ? 'ನಕ್ಷೆಯಲ್ಲಿ ನಿಮ್ಮ ಜಮೀನನ್ನು ಕ್ಲಿಕ್ ಮಾಡಿ ಅಥವಾ ಮಾರ್ಕರ್ ಸರಿಸಿ. ರಾಜ್ಯ, ಜಿಲ್ಲೆ, ತಾಲೂಕು ಮತ್ತು ಗ್ರಾಮ ವಿವರಗಳು ತಾನಾಗಿಯೇ ಭರ್ತಿಯಾಗುತ್ತವೆ.'
                : 'Click anywhere on the map or drag the marker to pin your farm location. Address details are auto-populated.'}
            </span>
          </div>

          {/* Administrative Form Fields */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-xs font-medium text-stone-600 mb-1">{t.profile.state}</label>
              <input
                type="text"
                value={profile.state}
                onChange={(e) => setProfile({ ...profile, state: e.target.value })}
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-stone-600 mb-1">{t.profile.district}</label>
              <select
                value={matchKarnatakaDistrict(profile.district) || profile.district}
                onChange={(e) => {
                  const newDistrict = e.target.value;
                  const dObj = KARNATAKA_DISTRICTS.find((d) => d.en === newDistrict);
                  const newCrops = getCommonCropsForDistrict(newDistrict);
                  if (dObj) {
                    setProfile({
                      ...profile,
                      district: newDistrict,
                      latitude: dObj.lat,
                      longitude: dObj.lon,
                      current_crops: newCrops,
                    });
                    if (mapInstanceRef.current && markerRef.current) {
                      mapInstanceRef.current.setView([dObj.lat, dObj.lon], 12);
                      markerRef.current.setLatLng([dObj.lat, dObj.lon]);
                      markerRef.current
                        .bindPopup(
                          `<b>${newDistrict}</b><br/><span style="color:#15803d;font-weight:600;font-size:12px;">District: ${newDistrict}</span><br/><span style="color:#78350f;font-size:11px;">Crops: ${newCrops.slice(0, 3).join(', ')}</span>`
                        )
                        .openPopup();
                    }
                  } else {
                    setProfile({
                      ...profile,
                      district: newDistrict,
                      current_crops: newCrops,
                    });
                  }
                }}
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm focus:bg-white focus:ring-2 focus:ring-krishi-500"
              >
                {KARNATAKA_DISTRICTS.map((d) => (
                  <option key={d.en} value={d.en}>
                    {d.en} ({d.kn})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-stone-600 mb-1">{t.profile.taluk}</label>
              <input
                type="text"
                value={profile.taluk || ''}
                onChange={(e) => setProfile({ ...profile, taluk: e.target.value })}
                placeholder="Taluk / Tehsil"
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-stone-600 mb-1">{t.profile.village}</label>
              <input
                type="text"
                value={profile.village || ''}
                onChange={(e) => setProfile({ ...profile, village: e.target.value })}
                placeholder="Village / Town"
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm"
              />
            </div>
          </div>
        </div>

        {/* Section 2: Soil & Land Details (Simplified: ONLY Farm Area kept per Requirement 2) */}
        <div className="pt-4 border-t border-stone-100">
          <h3 className="text-sm font-semibold text-krishi-900 uppercase tracking-wider mb-4 flex items-center">
            <Layers className="w-4 h-4 mr-1.5 text-krishi-600" />
            {language === 'kn' ? 'ಭೂಮಿ ವಿವರ (Soil & Land Details)' : 'Soil & Land Details'}
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-stone-600 mb-1">{t.profile.farmSize} (Acres)</label>
              <input
                type="number"
                step="0.1"
                min="0.1"
                value={profile.farm_size}
                onChange={(e) => setProfile({ ...profile, farm_size: parseFloat(e.target.value) || 0 })}
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm"
              />
            </div>
          </div>
        </div>

        {/* Section 3: Water & Irrigation */}
        <div className="pt-4 border-t border-stone-100">
          <h3 className="text-sm font-semibold text-krishi-900 uppercase tracking-wider mb-4 flex items-center">
            <Droplets className="w-4 h-4 mr-1.5 text-krishi-600" />
            {language === 'kn' ? 'ನೀರು ಮತ್ತು ನೀರಾವರಿ (Irrigation & Water)' : 'Irrigation & Water'}
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-medium text-stone-600 mb-1">{t.profile.irrigation}</label>
              <select
                value={profile.irrigation_available ? 'yes' : 'no'}
                onChange={(e) => setProfile({ ...profile, irrigation_available: e.target.value === 'yes' })}
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm"
              >
                <option value="yes">ಹೌದು (Available)</option>
                <option value="no">ಇಲ್ಲ - ಮಳೆಯಾಶ್ರಿತ (Rainfed)</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-stone-600 mb-1">{t.profile.irrigationType}</label>
              <input
                type="text"
                value={profile.irrigation_type}
                onChange={(e) => setProfile({ ...profile, irrigation_type: e.target.value })}
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-stone-600 mb-1">{t.profile.waterSource}</label>
              <select
                value={profile.water_source}
                onChange={(e) => setProfile({ ...profile, water_source: e.target.value })}
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm"
              >
                <option value="Borewell">Borewell (ಕೊಳವೆ ಬಾವಿ)</option>
                <option value="Canal">Canal (ಕಾಲುವೆ ನೀರು)</option>
                <option value="Open Well">Open Well (ತೆರೆದ ಬಾವಿ)</option>
                <option value="Farm Pond">Farm Pond (ಕೃಷಿ ಹೊಂಡ)</option>
                <option value="Rainfed">Rainfed (ಮಳೆ ನೀರು)</option>
              </select>
            </div>
          </div>
        </div>

        {/* Section 4: Current Crops & Season */}
        <div className="pt-4 border-t border-stone-100">
          <h3 className="text-sm font-semibold text-krishi-900 uppercase tracking-wider mb-4 flex items-center">
            <Calendar className="w-4 h-4 mr-1.5 text-krishi-600" />
            {language === 'kn' ? 'ಬೆಳೆಗಳು ಮತ್ತು ಋತು (Crops & Season)' : 'Crops & Season'}
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-stone-600 mb-1">{t.profile.season}</label>
              <select
                value={profile.farming_season}
                onChange={(e) => setProfile({ ...profile, farming_season: e.target.value })}
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm"
              >
                <option value="Kharif">Kharif (ಮುಂಗಾರು - ಜೂನ್ ರಿಂದ ಅಕ್ಟೋಬರ್)</option>
                <option value="Rabi">Rabi (ಹಿಂಗಾರು - ಅಕ್ಟೋಬರ್ ರಿಂದ ಫೆಬ್ರವರಿ)</option>
                <option value="Summer">Summer (ಬೇಸಿಗೆ - ಫೆಬ್ರವರಿ ರಿಂದ ಮೇ)</option>
              </select>
            </div>
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="block text-xs font-medium text-stone-600">
                  {t.profile.currentCrops}
                </label>
                <span className="text-[11px] font-semibold text-krishi-700 bg-krishi-50 px-2 py-0.5 rounded-md border border-krishi-200">
                  📍 {language === 'kn' ? `${profile.district} ಸಾಮಾನ್ಯ ಬೆಳೆಗಳು` : `${profile.district} Common Crops`}
                </span>
              </div>

              {/* Clickable Quick-Pick Badges for the Selected Location's Common Crops */}
              <div className="flex flex-wrap gap-1.5 mb-2.5">
                {commonDistrictCrops.map((cropName) => {
                  const isSelected = profile.current_crops.some(
                    (c) =>
                      c.toLowerCase() === cropName.toLowerCase() ||
                      cropName.toLowerCase().includes(c.toLowerCase()) ||
                      c.toLowerCase().includes(cropName.toLowerCase())
                  );
                  return (
                    <button
                      type="button"
                      key={cropName}
                      onClick={() => toggleCrop(cropName)}
                      className={`text-xs px-2.5 py-1 rounded-full font-medium transition flex items-center space-x-1 border ${
                        isSelected
                          ? 'bg-krishi-700 text-white border-krishi-700 shadow-xs'
                          : 'bg-stone-50 text-stone-700 border-stone-300 hover:bg-stone-100'
                      }`}
                    >
                      {isSelected ? (
                        <CheckCircle className="w-3 h-3 text-white inline shrink-0" />
                      ) : (
                        <span className="text-stone-400 font-bold shrink-0">+</span>
                      )}
                      <span>{cropName}</span>
                    </button>
                  );
                })}
              </div>

              <input
                type="text"
                value={profile.current_crops.join(', ')}
                onChange={(e) =>
                  setProfile({
                    ...profile,
                    current_crops: e.target.value.split(',').map((s) => s.trim()).filter(Boolean),
                  })
                }
                placeholder={
                  language === 'kn'
                    ? 'ಮೇಲಿನ ಬೆಳೆಗಳನ್ನು ಕ್ಲಿಕ್ ಮಾಡಿ ಅಥವಾ ಇತರ ಬೆಳೆಗಳನ್ನು ಟೈಪ್ ಮಾಡಿ'
                    : 'Click common crop badges above or type custom crops'
                }
                className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-lg text-sm focus:bg-white focus:ring-2 focus:ring-krishi-500 font-medium text-stone-800"
              />
              <p className="text-[11px] text-stone-500 mt-1">
                {language === 'kn'
                  ? 'ನಕ್ಷೆಯಲ್ಲಿ ಸ್ಥಳ ಬದಲಾಯಿಸಿದಂತೆ ಆಯಾ ಜಿಲ್ಲೆಯ ಸಾಮಾನ್ಯ ಬೆಳೆಗಳು ತಾನಾಗಿಯೇ ನವೀಕರಣಗೊಳ್ಳುತ್ತವೆ.'
                  : 'Common crops automatically change according to your selected farm location and district.'}
              </p>
            </div>
          </div>
        </div>

        {/* Submit Button */}
        <div className="pt-4 flex justify-end">
          <button
            type="submit"
            disabled={isLoading}
            className="flex items-center space-x-2 bg-krishi-700 hover:bg-krishi-800 text-white font-medium px-6 py-2.5 rounded-xl transition shadow-xs"
          >
            <Save className="w-4 h-4" />
            <span>{isLoading ? 'ಉಳಿಸಲಾಗುತ್ತಿದೆ...' : t.profile.saveBtn}</span>
          </button>
        </div>
      </form>
    </div>
  );
};
