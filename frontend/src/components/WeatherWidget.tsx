import React, { useState, useEffect } from 'react';
import {
  CloudSun,
  Droplets,
  Wind,
  CloudRain,
  RefreshCw,
  MapPin,
  Calendar,
  AlertTriangle,
  ChevronDown,
  ChevronUp,
  Sun,
  Cloud,
  CloudLightning,
  Sparkles,
  Search,
  X,
} from 'lucide-react';
import { Language, WeatherData } from '../types';
import { translations } from '../i18n/translations';
import { getWeatherData, getFarmerProfile } from '../services/api';
import {
  KARNATAKA_DISTRICTS,
  INDIAN_STATES_AND_REGIONS,
  findLocationCoordinates,
  matchKarnatakaDistrict,
} from '../utils/karnatakaGeo';

interface WeatherWidgetProps {
  language: Language;
  currentUser?: any;
}

export const WeatherWidget: React.FC<WeatherWidgetProps> = ({ language, currentUser }) => {
  const t = translations[language];
  const [activeDistrict, setActiveDistrict] = useState<string>(
    matchKarnatakaDistrict(currentUser?.district) || currentUser?.district || 'Mandya'
  );
  const [activeLat, setActiveLat] = useState<number | undefined>(currentUser?.latitude);
  const [activeLon, setActiveLon] = useState<number | undefined>(currentUser?.longitude);
  const [weather, setWeather] = useState<WeatherData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Search input modal/inline state for any Indian city or district
  const [isSearchOpen, setIsSearchOpen] = useState(false);
  const [searchInput, setSearchInput] = useState('');

  // Sync with user profile on login or profile update
  useEffect(() => {
    if (currentUser?.district) {
      const canonical = matchKarnatakaDistrict(currentUser.district) || currentUser.district;
      setActiveDistrict(canonical);
      const coords = findLocationCoordinates(canonical);
      setActiveLat(currentUser.latitude || coords?.lat);
      setActiveLon(currentUser.longitude || coords?.lon);
    } else {
      getFarmerProfile().then((p) => {
        if (p?.district) {
          const canonical = matchKarnatakaDistrict(p.district) || p.district;
          setActiveDistrict(canonical);
          const coords = findLocationCoordinates(canonical);
          setActiveLat(p.latitude || coords?.lat);
          setActiveLon(p.longitude || coords?.lon);
        }
      });
    }
  }, [currentUser]);

  const fetchWeather = async (district: string, lat?: number, lon?: number) => {
    setIsLoading(true);
    setErrorMsg(null);
    try {
      const data = await getWeatherData(district, lat, lon, language);
      if (data && data.available) {
        setWeather(data);
        setErrorMsg(null);
      } else {
        setWeather(data);
        setErrorMsg(
          data?.message ||
          (language === 'kn'
            ? 'ಹವಾಮಾನ ಮಾಹಿತಿ ಲಭ್ಯವಿಲ್ಲ'
            : language === 'hi'
            ? 'मौसम की जानकारी उपलब्ध नहीं है'
            : 'Weather information unavailable')
        );
      }
    } catch (err) {
      console.error('Weather widget fetch error:', err);
      setErrorMsg(
        language === 'kn'
          ? 'ಹವಾಮಾನ ಮಾಹಿತಿ ಪಡೆಯಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ.'
          : language === 'hi'
          ? 'मौसम की जानकारी प्राप्त करने में असमर्थ।'
          : 'Unable to retrieve live weather data.'
      );
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchWeather(activeDistrict, activeLat, activeLon);
  }, [activeDistrict, activeLat, activeLon, language]);

  const handleDistrictChange = (dist: string) => {
    if (!dist || !dist.trim()) return;
    const cleanDist = dist.trim();
    setActiveDistrict(cleanDist);

    const coords = findLocationCoordinates(cleanDist);
    if (coords) {
      setActiveLat(coords.lat);
      setActiveLon(coords.lon);
      fetchWeather(cleanDist, coords.lat, coords.lon);
    } else if (currentUser?.district && cleanDist.toLowerCase() === currentUser.district.toLowerCase()) {
      setActiveLat(currentUser.latitude);
      setActiveLon(currentUser.longitude);
      fetchWeather(cleanDist, currentUser.latitude, currentUser.longitude);
    } else {
      setActiveLat(undefined);
      setActiveLon(undefined);
      fetchWeather(cleanDist, undefined, undefined);
    }
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchInput.trim()) {
      handleDistrictChange(searchInput.trim());
      setIsSearchOpen(false);
      setSearchInput('');
    }
  };

  const getWeatherIcon = (code?: number) => {
    if (code === undefined || code === 0 || code === 1) {
      return <Sun className="w-6 h-6 text-[#9ACD32] animate-spin-slow" />;
    }
    if (code === 2 || code === 3) {
      return <CloudSun className="w-6 h-6 text-[#A8D44C]" />;
    }
    if (code >= 51 && code <= 82) {
      return <CloudRain className="w-6 h-6 text-sky-400" />;
    }
    if (code >= 95) {
      return <CloudLightning className="w-6 h-6 text-amber-400" />;
    }
    return <Cloud className="w-6 h-6 text-stone-400" />;
  };

  const formatUpdateTime = (isoString?: string) => {
    if (!isoString) return '';
    try {
      const d = new Date(isoString);
      return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch {
      return '';
    }
  };

  // Check if activeDistrict is in predefined options
  const isCustomLocation =
    !KARNATAKA_DISTRICTS.some((d) => d.en.toLowerCase() === activeDistrict.toLowerCase()) &&
    !INDIAN_STATES_AND_REGIONS.some((d) => d.en.toLowerCase() === activeDistrict.toLowerCase());

  // Location selector component used in header & error view
  const renderLocationSelector = (customClass = '') => (
    <div className={`inline-flex items-center space-x-1.5 ${customClass}`}>
      <select
        value={activeDistrict}
        onChange={(e) => handleDistrictChange(e.target.value)}
        className="bg-[#0A0F0D] font-bold text-white text-xs sm:text-sm rounded-lg px-2.5 py-1 border border-[rgba(154,205,50,0.35)] focus:outline-none cursor-pointer hover:border-[#9ACD32] transition"
        title="Select state or district"
      >
        {isCustomLocation && (
          <option value={activeDistrict} className="bg-[#0A0F0D] text-[#9ACD32] font-bold">
            📍 {activeDistrict}
          </option>
        )}
        <optgroup label={language === 'kn' ? 'ಕರ್ನಾಟಕ ಜಿಲ್ಲೆಗಳು' : 'Karnataka Districts'}>
          {KARNATAKA_DISTRICTS.map((d) => (
            <option key={d.en} value={d.en} className="bg-[#0A0F0D] text-white">
              {d.en} ({d.kn})
            </option>
          ))}
        </optgroup>
        <optgroup label={language === 'kn' ? 'ಇತರ ರಾಜ್ಯಗಳು ಮತ್ತು ನಗರಗಳು' : 'Other Indian States & Regions'}>
          {INDIAN_STATES_AND_REGIONS.map((d) => (
            <option key={d.en} value={d.en} className="bg-[#0A0F0D] text-white">
              {d.en} ({d.kn})
            </option>
          ))}
        </optgroup>
      </select>

      {/* Quick Search Button */}
      <button
        type="button"
        onClick={() => setIsSearchOpen(!isSearchOpen)}
        className="p-1 rounded-lg text-stone-400 hover:text-[#9ACD32] hover:bg-white/5 transition"
        title={language === 'kn' ? 'ಇತರ ಸ್ಥಳ ಹುಡುಕಿ' : 'Search any Indian place'}
      >
        <Search className="w-3.5 h-3.5" />
      </button>
    </div>
  );

  // Error / Unavailable State
  if (errorMsg || (weather && !weather.available)) {
    return (
      <div className="bg-[#141A17]/85 backdrop-blur-md border border-[rgba(154,205,50,0.2)] rounded-2xl p-4 shadow-xl text-xs text-[#B0B0B0]">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center space-x-2 text-white font-bold flex-wrap gap-y-1">
            <div className="w-7 h-7 rounded-lg bg-[#9ACD32]/10 border border-[#9ACD32]/30 flex items-center justify-center text-[#9ACD32]">
              <CloudSun className="w-4 h-4" />
            </div>
            <span>{t.weather?.title || 'Weather Report'}</span>
            <span className="text-stone-500">•</span>
            {renderLocationSelector()}
          </div>
          <button
            onClick={() => fetchWeather(activeDistrict, activeLat, activeLon)}
            disabled={isLoading}
            className="p-1.5 rounded-lg text-stone-400 hover:text-[#9ACD32] hover:bg-white/5 transition"
            title="Refresh"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? 'animate-spin text-[#9ACD32]' : ''}`} />
          </button>
        </div>

        {/* Search Input Bar if toggled */}
        {isSearchOpen && (
          <form onSubmit={handleSearchSubmit} className="mb-3 flex items-center space-x-2">
            <input
              type="text"
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
              placeholder={language === 'kn' ? 'ಯಾವುದೇ ರಾಜ್ಯ / ಜಿಲ್ಲೆ ನಮೂದಿಸಿ (उदा: Pune, Punjab, Jaipur)...' : 'Enter any Indian district or state...'}
              className="flex-1 bg-[#0A0F0D] border border-[#9ACD32]/40 rounded-xl px-3 py-1.5 text-xs text-white focus:outline-none focus:border-[#9ACD32]"
              autoFocus
            />
            <button
              type="submit"
              className="px-3 py-1.5 rounded-xl bg-[#9ACD32] text-[#0A0F0D] font-bold text-xs hover:bg-[#A8D44C]"
            >
              {language === 'kn' ? 'ಹುಡುಕಿ' : 'Search'}
            </button>
            <button
              type="button"
              onClick={() => setIsSearchOpen(false)}
              className="p-1 text-stone-400 hover:text-white"
            >
              <X className="w-4 h-4" />
            </button>
          </form>
        )}

        <div className="bg-amber-950/40 border border-amber-600/30 rounded-xl p-3 flex items-start space-x-2 text-amber-200">
          <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
          <div className="flex-1">
            <p className="leading-relaxed">
              {errorMsg || weather?.message || t.weather?.errorMsg || 'Weather data unavailable.'}
            </p>
            <button
              onClick={() => fetchWeather(activeDistrict, activeLat, activeLon)}
              disabled={isLoading}
              className="mt-2 inline-flex items-center space-x-1 text-xs font-bold text-[#9ACD32] hover:underline"
            >
              <RefreshCw className={`w-3 h-3 mr-0.5 ${isLoading ? 'animate-spin' : ''}`} />
              <span>{isLoading ? (language === 'kn' ? 'ಪಡೆಯಲಾಗುತ್ತಿದೆ...' : 'Refreshing...') : (t.weather?.retry || 'Retry')}</span>
            </button>
          </div>
        </div>
      </div>
    );
  }

  // Loading Placeholder
  if (isLoading && !weather) {
    return (
      <div className="bg-[#141A17]/85 backdrop-blur-md border border-[rgba(154,205,50,0.2)] rounded-2xl p-4 shadow-xl flex items-center justify-between text-xs text-[#B0B0B0] animate-pulse">
        <div className="flex items-center space-x-2.5">
          <div className="w-7 h-7 rounded-lg bg-[#9ACD32]/10 border border-[#9ACD32]/30 flex items-center justify-center text-[#9ACD32]">
            <CloudSun className="w-4 h-4" />
          </div>
          <span>{language === 'kn' ? 'ನೈಜ ಹವಾಮಾನ ವಿವರಗಳನ್ನು ಪಡೆಯಲಾಗುತ್ತಿದೆ...' : 'Fetching live agricultural weather...'}</span>
        </div>
        <RefreshCw className="w-3.5 h-3.5 animate-spin text-[#9ACD32]" />
      </div>
    );
  }

  if (!weather) return null;

  return (
    <div className="bg-[#141A17]/80 backdrop-blur-xl border border-[rgba(154,205,50,0.2)] rounded-2xl shadow-xl overflow-hidden transition-all duration-200 text-[#B0B0B0]">
      {/* Search Input Drawer when open */}
      {isSearchOpen && (
        <form onSubmit={handleSearchSubmit} className="p-3 bg-[#0A0F0D] border-b border-[rgba(154,205,50,0.25)] flex items-center space-x-2 animate-in fade-in">
          <MapPin className="w-4 h-4 text-[#9ACD32] shrink-0" />
          <input
            type="text"
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            placeholder={language === 'kn' ? 'ಯಾವುದೇ ರಾಜ್ಯ ಅಥವಾ ಜಿಲ್ಲೆ ಹೆಸರನ್ನು ನಮೂದಿಸಿ (ಉದಾ: Pune, Punjab, Jaipur)...' : 'Type any Indian district, city or state name (e.g. Pune, Ludhiana, Jaipur)...'}
            className="flex-1 bg-transparent border-none text-xs sm:text-sm text-white focus:outline-none placeholder-stone-500"
            autoFocus
          />
          <button
            type="submit"
            className="px-3 py-1 rounded-lg bg-[#9ACD32] text-[#0A0F0D] font-bold text-xs hover:bg-[#A8D44C]"
          >
            {language === 'kn' ? 'ಹುಡುಕಿ' : 'Find Weather'}
          </button>
          <button
            type="button"
            onClick={() => setIsSearchOpen(false)}
            className="p-1 text-stone-400 hover:text-white"
          >
            <X className="w-4 h-4" />
          </button>
        </form>
      )}

      {/* Compact Main Bar */}
      <div className="p-3.5 sm:p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        {/* Left: Location & Current Temperature */}
        <div className="flex items-center space-x-3.5">
          <div className="w-12 h-12 rounded-xl bg-[#0A0F0D] border border-[rgba(154,205,50,0.25)] flex items-center justify-center shrink-0 shadow-inner">
            {getWeatherIcon(weather.weather_code)}
          </div>
          <div>
            <div className="flex items-center space-x-1.5 flex-wrap gap-y-1">
              <MapPin className="w-3.5 h-3.5 text-[#9ACD32] shrink-0" />
              {/* Enhanced District / State Dropdown Selector */}
              {renderLocationSelector()}
              <span className="text-[10px] text-stone-500">
                ({formatUpdateTime(weather.updated_at)})
              </span>
              {weather.source && (
                <span className="text-[10px] bg-[#9ACD32]/10 text-[#9ACD32] px-2 py-0.5 rounded-full border border-[#9ACD32]/30 font-semibold">
                  {weather.source.includes('OpenWeather') ? '⛅ OpenWeather Live' : '🛰️ Agromet Live'}
                </span>
              )}
            </div>
            <div className="flex items-baseline space-x-2.5 mt-0.5">
              <span className="text-2xl sm:text-3xl font-black text-white tracking-tight">
                {weather.temperature_celsius?.toFixed(1)}°C
              </span>
              <span className="text-xs font-semibold text-[#9ACD32] capitalize">
                {weather.condition}
              </span>
            </div>
          </div>
        </div>

        {/* Center / Right: Key Agricultural Micro-Metrics */}
        <div className="flex items-center space-x-3 sm:space-x-5 text-xs border-t sm:border-t-0 pt-2 sm:pt-0 border-white/5">
          <div className="flex items-center space-x-1.5">
            <div className="w-6 h-6 rounded-lg bg-sky-500/10 border border-sky-500/20 flex items-center justify-center text-sky-400">
              <Droplets className="w-3.5 h-3.5" />
            </div>
            <div>
              <span className="text-[10px] text-stone-400 block leading-tight">{t.weather?.humidity || 'Humidity'}</span>
              <strong className="text-white font-bold">{weather.humidity_pct}%</strong>
            </div>
          </div>

          <div className="flex items-center space-x-1.5">
            <div className="w-6 h-6 rounded-lg bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400">
              <CloudRain className="w-3.5 h-3.5" />
            </div>
            <div>
              <span className="text-[10px] text-stone-400 block leading-tight">{t.weather?.rainProbability || 'Rain Chance'}</span>
              <strong className="text-white font-bold">{weather.rainfall_probability}%</strong>
            </div>
          </div>

          <div className="hidden md:flex items-center space-x-1.5">
            <div className="w-6 h-6 rounded-lg bg-[#9ACD32]/10 border border-[#9ACD32]/20 flex items-center justify-center text-[#9ACD32]">
              <Wind className="w-3.5 h-3.5" />
            </div>
            <div>
              <span className="text-[10px] text-stone-400 block leading-tight">{t.weather?.wind || 'Wind'}</span>
              <strong className="text-white font-bold">{weather.wind_speed_kmh} km/h</strong>
            </div>
          </div>

          {/* Action buttons */}
          <div className="flex items-center space-x-2 ml-auto">
            <button
              onClick={() => fetchWeather(activeDistrict, activeLat, activeLon)}
              disabled={isLoading}
              className="p-2 rounded-xl text-stone-400 hover:text-[#9ACD32] hover:bg-white/5 transition border border-white/5"
              title={t.weather?.refresh || 'Refresh'}
            >
              <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? 'animate-spin text-[#9ACD32]' : ''}`} />
            </button>

            <button
              onClick={() => setIsExpanded(!isExpanded)}
              className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-white/5 hover:bg-white/10 text-stone-200 border border-white/10 transition"
            >
              <span className="hidden sm:inline">
                {isExpanded
                  ? language === 'kn'
                    ? 'ಮುಚ್ಚಿ'
                    : 'Less'
                  : language === 'kn'
                  ? '3 ದಿನಗಳ ಮುನ್ಸೂಚನೆ'
                  : '3-Day Forecast'}
              </span>
              {isExpanded ? <ChevronUp className="w-3.5 h-3.5 text-[#9ACD32]" /> : <ChevronDown className="w-3.5 h-3.5 text-[#9ACD32]" />}
            </button>
          </div>
        </div>
      </div>

      {/* Expandable Section: 3-Day Upcoming Forecast & Advisory */}
      {isExpanded && (
        <div className="bg-[#0A0F0D]/80 border-t border-[rgba(154,205,50,0.15)] p-4 space-y-3 animate-in fade-in duration-150">
          {/* Advisory banner if available */}
          {weather.agricultural_advisory && (
            <div className="bg-[#9ACD32]/10 border border-[#9ACD32]/25 rounded-xl px-4 py-2.5 text-xs text-[#9ACD32] flex items-start space-x-2.5">
              <Sparkles className="w-4 h-4 shrink-0 text-[#9ACD32] mt-0.5" />
              <div>
                <strong className="text-white mr-1.5">{t.weather?.advisory || 'Agro-Advisory'}:</strong>
                <span className="leading-relaxed">{weather.agricultural_advisory}</span>
              </div>
            </div>
          )}

          {/* 3-Day Forecast Cards */}
          {weather.forecast && weather.forecast.length > 0 && (
            <div>
              <div className="text-[11px] font-bold text-stone-400 uppercase tracking-wider mb-2 flex items-center space-x-1.5">
                <Calendar className="w-3.5 h-3.5 text-[#9ACD32]" />
                <span>{t.weather?.forecast || 'Upcoming 3-Day Forecast'}</span>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                {weather.forecast.map((day, idx) => (
                  <div
                    key={idx}
                    className="bg-[#141A17]/90 border border-white/10 hover:border-[#9ACD32]/40 rounded-xl p-3 shadow-md flex flex-col justify-between transition"
                  >
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="text-xs font-bold text-white">
                        {new Date(day.date).toLocaleDateString(undefined, {
                          weekday: 'short',
                          month: 'short',
                          day: 'numeric',
                        })}
                      </span>
                      {getWeatherIcon(day.weather_code)}
                    </div>
                    <div className="text-xs text-[#B0B0B0] line-clamp-1 mb-2 font-medium">
                      {day.condition}
                    </div>
                    <div className="flex items-center justify-between text-xs text-stone-400 pt-2 border-t border-white/5">
                      <span className="text-white font-medium">
                        🌡️ {day.temp_min?.toFixed(0)}° / {day.temp_max?.toFixed(0)}°C
                      </span>
                      <span className="font-bold text-sky-400">
                        🌧️ {day.rain_probability}%
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
