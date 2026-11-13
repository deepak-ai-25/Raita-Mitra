import React from 'react';
import {
  MessageSquare,
  User,
  Sprout,
  Calculator,
  ShieldCheck,
  TrendingUp,
  Calendar,
  FileText,
  MapPin,
  Languages,
  Wifi,
  WifiOff,
  Sparkles,
  LogIn,
  LogOut
} from 'lucide-react';
import { Language } from '../types';
import { translations } from '../i18n/translations';

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  language: Language;
  setLanguage: (lang: Language) => void;
  isOnline: boolean;
  groqConfigured: boolean;
  currentUser?: any;
  onLogout?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  activeTab,
  setActiveTab,
  language,
  setLanguage,
  isOnline,
  groqConfigured,
  currentUser,
  onLogout,
}) => {
  const t = translations[language];

  const navItems = [
    { id: 'chat', label: t.nav.chat, icon: MessageSquare },
    { id: 'profile', label: t.nav.profile, icon: User },
    { id: 'crops', label: t.nav.crops, icon: Sprout },
    { id: 'calculator', label: t.nav.calculator, icon: Calculator },
    { id: 'schemes', label: t.nav.schemes, icon: ShieldCheck },
    { id: 'market', label: t.nav.market, icon: TrendingUp },
    { id: 'calendar', label: t.nav.calendar, icon: Calendar },
    { id: 'documents', label: t.nav.documents, icon: FileText },
    { id: 'services', label: t.nav.services, icon: MapPin },
  ];

  return (
    <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-krishi-100 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Brand */}
          <div className="flex items-center space-x-3 cursor-pointer" onClick={() => setActiveTab('chat')}>
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-krishi-700 to-krishi-500 flex items-center justify-center text-white shadow-md shadow-krishi-200">
              <Sprout className="w-6 h-6 animate-pulse" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="font-bold text-xl text-krishi-900 tracking-tight font-serif">
                  {t.appName}
                </span>
                <span className="hidden sm:inline-block px-2 py-0.5 text-xs font-semibold rounded-full bg-krishi-100 text-krishi-800 border border-krishi-200">
                  AI Groq
                </span>
              </div>
              <p className="hidden md:block text-xs text-stone-500">{t.tagline}</p>
            </div>
          </div>

          {/* Desktop Navigation Links */}
          <nav className="hidden lg:flex items-center space-x-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`flex items-center space-x-1.5 px-3 py-2 rounded-lg text-xs font-medium transition-all ${
                    isActive
                      ? 'bg-krishi-50 text-krishi-800 font-semibold shadow-xs border border-krishi-200'
                      : 'text-stone-600 hover:text-krishi-700 hover:bg-stone-50'
                  }`}
                >
                  <Icon className={`w-4 h-4 ${isActive ? 'text-krishi-600' : 'text-stone-400'}`} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Controls: User Status, Language Selector & Online status */}
          <div className="flex items-center space-x-3">
            {/* User Login / Profile Pill */}
            {currentUser ? (
              <div className="flex items-center space-x-2 bg-stone-50 border border-stone-200 rounded-lg px-2.5 py-1">
                <div className="text-left text-xs hidden sm:block">
                  <span className="font-bold text-stone-800 block leading-tight truncate max-w-[120px]">
                    {currentUser.full_name || currentUser.phone_or_email}
                  </span>
                  <span className="text-[10px] text-krishi-700 font-medium">
                    📍 {currentUser.district || 'Karnataka'}
                  </span>
                </div>
                <button
                  onClick={onLogout}
                  className="p-1 text-stone-400 hover:text-rose-600 transition"
                  title="Logout (ಲಾಗ್‌ಔಟ್)"
                >
                  <LogOut className="w-3.5 h-3.5" />
                </button>
              </div>
            ) : (
              <button
                onClick={() => setActiveTab('login')}
                className={`flex items-center space-x-1 px-3 py-1.5 rounded-lg text-xs font-bold transition shadow-xs ${
                  activeTab === 'login'
                    ? 'bg-krishi-800 text-white'
                    : 'bg-krishi-700 hover:bg-krishi-800 text-white'
                }`}
              >
                <LogIn className="w-3.5 h-3.5" />
                <span>{language === 'kn' ? 'ಲಾಗಿನ್' : 'Login'}</span>
              </button>
            )}

            {/* Language Switcher */}
            <div className="relative flex items-center bg-stone-100 rounded-lg p-0.5 border border-stone-200">
              <Languages className="w-4 h-4 ml-2 mr-1 text-stone-500" />
              <button
                onClick={() => setLanguage('kn')}
                className={`px-2 py-1 rounded-md text-xs font-semibold transition-all ${
                  language === 'kn'
                    ? 'bg-white text-krishi-800 shadow-xs border border-stone-200'
                    : 'text-stone-600 hover:text-stone-900'
                }`}
              >
                ಕನ್ನಡ
              </button>
              <button
                onClick={() => setLanguage('en')}
                className={`px-2 py-1 rounded-md text-xs font-semibold transition-all ${
                  language === 'en'
                    ? 'bg-white text-krishi-800 shadow-xs border border-stone-200'
                    : 'text-stone-600 hover:text-stone-900'
                }`}
              >
                EN
              </button>
              <button
                onClick={() => setLanguage('hi')}
                className={`px-2 py-1 rounded-md text-xs font-semibold transition-all ${
                  language === 'hi'
                    ? 'bg-white text-krishi-800 shadow-xs border border-stone-200'
                    : 'text-stone-600 hover:text-stone-900'
                }`}
              >
                हिन्दी
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Mobile Horizontal Navigation Bar */}
      <div className="lg:hidden border-t border-stone-200 bg-stone-50/90 overflow-x-auto py-1 px-2 flex space-x-1 scrollbar-none">
        <button
          onClick={() => setActiveTab('login')}
          className={`flex items-center space-x-1 px-3 py-1.5 rounded-lg text-xs whitespace-nowrap font-medium shrink-0 ${
            activeTab === 'login'
              ? 'bg-krishi-800 text-white font-semibold'
              : 'bg-white text-krishi-800 border border-krishi-200'
          }`}
        >
          <LogIn className="w-3.5 h-3.5" />
          <span>{currentUser ? 'ಖಾತೆ (Account)' : 'ಲಾಗಿನ್ (Login)'}</span>
        </button>

        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              className={`flex items-center space-x-1 px-3 py-1.5 rounded-lg text-xs whitespace-nowrap font-medium shrink-0 ${
                isActive
                  ? 'bg-krishi-600 text-white shadow-xs font-semibold'
                  : 'bg-white text-stone-700 border border-stone-200'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{item.label}</span>
            </button>
          );
        })}
      </div>
    </header>
  );
};
