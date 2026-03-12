export type ConfidenceLevel = "low" | "medium" | "high";

export interface AnalysisInput {
  candidate_name: string;
  target_role: string;
  cv_text: string;
  job_search_summary: string;
  github_url?: string;
  declared_skills: string;
  tenant_id: string;
}

export interface ScoreBreakdown {
  cv_score: number;
  job_search_score: number;
  project_quality_score: number;
  skill_gap_score: number;
  overall_score: number;
}

export interface RoadmapPhase {
  phase: string;
  timeline: string;
  actions: string[];
  expected_outcome: string;
}

export interface DashboardSignals {
  user_dashboard: string;
  hr_consultant_dashboard: string;
  super_admin_dashboard: string;
  licensing_dashboard: string;
}

export interface GovernanceSignals {
  transparency: string;
  workers: string;
  community: string;
  environment: string;
  customers: string;
  sustainability: string;
}

export interface AnalysisResponse {
  analysis_id: number;
  scores: ScoreBreakdown;
  strengths: string[];
  weaknesses: string[];
  missing_skills: string[];
  roadmap: RoadmapPhase[];
  dashboard_signals: DashboardSignals;
  governance: GovernanceSignals;
  audit: {
    generated_at: string;
    model: string;
    confidence: ConfidenceLevel;
    rationale: string[];
  };
  agent_trace: {
    plan_steps: string[];
    tools_used: string[];
    memory_summary: {
      recent_candidate_runs: number;
      tenant_baseline_samples: number;
    };
    policy_notes: string[];
    model_fallback: boolean;
    tool_confidence: Record<string, number>;
    reflection_summary: string[];
    iterations: Array<{
      iteration_index: number;
      plan_steps: string[];
      reflection_notes: string[];
      avg_confidence: number;
    }>;
  };
}

export interface HRCandidateItem {
  analysis_id: number;
  tenant_id: string;
  candidate_name: string;
  target_role: string;
  overall_score: number;
  risk_level: "high" | "medium" | "low";
  consultant_action: string;
  generated_at: string;
}

export interface HRQueueResponse {
  items: HRCandidateItem[];
}

export interface AdminMetricsResponse {
  total_analyses: number;
  unique_candidates: number;
  avg_overall_score: number;
  avg_cv_score: number;
  avg_job_search_score: number;
  avg_project_quality_score: number;
  avg_skill_gap_score: number;
  high_risk_count: number;
  medium_risk_count: number;
  low_risk_count: number;
}

export interface LicensingUsageResponse {
  tenant_id: string;
  request_count: number;
  analysis_count: number;
  last_activity_at: string | null;
}

export interface EventLogItem {
  event_id: number;
  event_type: string;
  tenant_id: string;
  candidate_name: string;
  created_at: string;
  details: string;
}

export interface EventLogResponse {
  items: EventLogItem[];
}
