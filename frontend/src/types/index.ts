export type Language = 'kn' | 'en' | 'hi';

export interface CitationItem {
  title: string;
  publishing_org: string;
  url?: string;
  passage?: string;
  last_verified?: string;
}

export interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  content: string;
  language: Language;
  citations?: CitationItem[];
  follow_up_questions?: string[];
  warnings?: string[];
  provider?: string;
  created_at: string;
}

export interface FarmerProfile {
  id?: number;
  full_name?: string;
  farm_name: string;
  state: string;
  district: string;
  taluk?: string;
  village?: string;
  latitude?: number;
  longitude?: number;
  farm_size: number;
  farm_size_unit: string;
  soil_type?: string;
  soil_ph?: number;
  nitrogen_level?: string;
  phosphorus_level?: string;
  potassium_level?: string;
  organic_carbon?: number;
  irrigation_available: boolean;
  irrigation_type: string;
  water_source: string;
  current_crops: string[];
  previous_crops: string[];
  farming_season: string;
  farming_type: string;
  budget_range: string;
}

export interface WeatherForecastItem {
  date: string;
  temp_max?: number;
  temp_min?: number;
  rain_probability?: number;
  condition: string;
  weather_code?: number;
}

export interface WeatherData {
  available: boolean;
  location_name: string;
  latitude?: number;
  longitude?: number;
  temperature_celsius?: number;
  humidity_pct?: number;
  condition?: string;
  weather_code?: number;
  wind_speed_kmh?: number;
  precipitation_mm?: number;
  rainfall_probability?: number;
  forecast?: WeatherForecastItem[];
  agricultural_advisory?: string;
  source?: string;
  updated_at: string;
  message?: string;
}

export interface CropSuitabilityItem {
  crop_id: number;
  crop_name: string;
  crop_name_kn: string;
  crop_name_hi: string;
  category: string;
  suitability_score: number;
  is_high_value_alternative: boolean;
  suitability_explanation: string;
  soil_match: string;
  water_requirements: string;
  growing_duration_days: string;
  planting_season: string;
  estimated_cost_per_acre: string;
  estimated_yield_per_acre: string;
  major_risks: string;
  citations: CitationItem[];
}

export interface CostBreakdown {
  seeds: number;
  land_preparation: number;
  fertilizers_and_manure: number;
  crop_protection_and_pesticides: number;
  irrigation_electricity: number;
  labor: number;
  machinery_rent: number;
  harvesting: number;
  packaging_and_bags: number;
  transportation: number;
  storage_and_market_cess: number;
}

export interface ScenarioResult {
  scenario: string;
  yield_amount: number;
  yield_unit: string;
  price_per_unit: number;
  gross_revenue: number;
  total_costs: number;
  net_return: number;
  roi_percentage: number;
}

export interface ProfitabilityResponse {
  crop_name: string;
  farm_area: number;
  area_unit: string;
  total_cost: number;
  cost_per_area_unit: number;
  gross_revenue: number;
  net_return: number;
  break_even_price: number;
  roi_percentage: number;
  break_even_yield: number;
  scenarios: ScenarioResult[];
  cost_breakdown_percentages: Record<string, number>;
  disclaimer: string;
}

export interface ConditionEvaluation {
  rule_code: string;
  description: string;
  field_name: string;
  status: 'SATISFIED' | 'NOT_SATISFIED' | 'UNKNOWN' | 'NOT_APPLICABLE';
  explanation: string;
}

export interface SchemeResult {
  scheme_id: number;
  scheme_code: string;
  scheme_name: string;
  scheme_name_kn: string;
  administering_authority: string;
  overall_status: 'POTENTIALLY_ELIGIBLE' | 'POTENTIALLY_INELIGIBLE' | 'MORE_INFO_REQUIRED';
  status_explanation: string;
  conditions: ConditionEvaluation[];
  required_documents: string[];
  benefits_summary: string;
  application_procedure?: string;
  official_url?: string;
  last_verified_date: string;
}

export interface MarketObservation {
  id: number;
  commodity_name: string;
  commodity_name_kn?: string;
  variety: string;
  market_center: string;
  district: string;
  state: string;
  min_price: number;
  max_price: number;
  modal_price: number;
  price_unit: string;
  observation_date: string;
  source: string;
}

export interface CropTask {
  id: number;
  task_title_en: string;
  task_title_kn: string;
  task_description?: string;
  due_date: string;
  priority: string;
  status: 'PENDING' | 'COMPLETED' | 'SNOOZED';
  rationale?: string;
}

export interface CropPlan {
  id: number;
  crop_name: string;
  planting_date: string;
  total_area: number;
  area_unit: string;
  status: string;
  tasks: CropTask[];
}

export interface UploadedDocument {
  id: number;
  file_name: string;
  document_category: string;
  ocr_status: string;
  extracted_text?: string;
  structured_data: Record<string, any>;
  plain_explanation?: string;
  created_at: string;
}
