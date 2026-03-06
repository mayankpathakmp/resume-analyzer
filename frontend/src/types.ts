export interface AnalysisResult {
  score: number;
  summary: Record<string, number>;
  skills: Record<string, string[]>;
  experience: {
    year_range: string;
    estimated_years: number;
    has_section: boolean;
  };
  education: {
    degrees: string[];
    has_section: boolean;
  };
  suggestions: string[];
  keyword_match: {
    similarity_pct?: number;
    matched_keywords?: string[];
    missing_keywords?: string[];
    match_rate?: number;
  };
}
