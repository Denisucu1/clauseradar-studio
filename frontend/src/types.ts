/** All TypeScript data shapes matching FastAPI Pydantic schemas 1-to-1. */

export interface UserProfile {
  id: number;
  email: string;
  full_name: string;
  role: string;
  created_at: string;
}

export interface AuthTokenResponse {
  access_token: string;
  token_type: string;
  user: UserProfile;
}

export interface SampleContract {
  id: string;
  title: string;
  contract_type: string;
  language: string;
  description: string;
}

export type RiskLevel = "safe" | "warning" | "critical";

export interface ClauseItem {
  id: number;
  clause_code: string;
  title: string;
  page_number: number;
  original_text: string;
  risk_level: RiskLevel;
  risk_category: string;
  plain_explanation: string;
  recommended_rewrite: string;
  estimated_exposure_eur: number;
}

export interface TrapEdge {
  source: string;
  target: string;
  severity: string;
  title: string;
  explanation: string;
}

export interface FinancialTerms {
  monthly_amount_eur: number;
  contract_months: number;
  deposit_eur: number;
  early_exit_penalty_eur: number;
  daily_late_penalty_pct: number;
  notice_days: number;
}

export interface ContractDetail {
  id: number;
  title: string;
  contract_type: string;
  language: string;
  page_count: number;
  safety_score: number;
  summary: string;
  created_at: string;
  raw_text: string;
  financial_terms: FinancialTerms;
  trap_edges: TrapEdge[];
  clauses: ClauseItem[];
}

export interface SimulationBreakdownItem {
  label: string;
  current_eur: number;
  fair_eur: number;
  explanation: string;
}

export interface TimelineCurvePoint {
  month: number;
  current_loss_eur: number;
  fair_loss_eur: number;
}

export interface WhatIfSimulationResponse {
  inputs: {
    monthly_amount_eur: number;
    contract_months: number;
    exit_at_month: number;
    late_payment_days: number;
    missed_renewal_window: boolean;
    unannounced_exit: boolean;
  };
  current_extra_loss_eur: number;
  fair_extra_loss_eur: number;
  money_saved_by_renegotiating_eur: number;
  breakdown: SimulationBreakdownItem[];
  timeline_curve: TimelineCurvePoint[];
}

export interface CitationItem {
  clause_id: number;
  clause_code: string;
  title: string;
  page_number: number;
  risk_level: RiskLevel;
  relevance_score: number;
  exact_quote: string;
}

export interface AskContractResponse {
  answer: string;
  grounded: boolean;
  provider: string;
  citations: CitationItem[];
}

export interface ClauseDiffItem {
  clause_code: string;
  title: string;
  change_type: string;
  impact: string;
  old_risk: string;
  new_risk: string;
  old_text: string;
  new_text: string;
  removed_words: string[];
  added_words: string[];
  explanation: string;
}

export interface CompareVersionsResponse {
  safety_score_v1: number;
  safety_score_v2: number;
  sneaky_traps_count: number;
  extra_financial_exposure_eur: number;
  verdict: string;
  changes: ClauseDiffItem[];
}

export interface NegotiationStrategyOption {
  id: "diplomatic" | "balanced" | "firm";
  label: string;
  acceptance_probability_pct: number;
  protection_score_pct: number;
  summary: string;
  proposed_clause_text: string;
}

export interface DialogueTurn {
  round: number;
  speaker: "advocate" | "counterparty";
  speaker_label: string;
  message: string;
}

export interface NegotiateClauseResponse {
  clause_code: string;
  selected_strategy: "diplomatic" | "balanced" | "firm";
  recommended_strategy: string;
  strategies: NegotiationStrategyOption[];
  dialogue: DialogueTurn[];
  ready_to_send_message: string;
}

export interface ExportFairContractResponse {
  title: string;
  repaired_clauses_count: number;
  eliminated_exposure_eur: number;
  fair_contract_text: string;
}
