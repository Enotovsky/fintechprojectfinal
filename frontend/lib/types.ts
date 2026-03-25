export type UserRole = "APPLICANT" | "CREDIT_MANAGER" | "RISK_ANALYST" | "ADMIN";

export type ApplicationStatus = "DRAFT" | "SUBMITTED" | "UNDER_REVIEW" | "DECIDED";
export type DecisionType = "APPROVE" | "REJECT" | "MANUAL_REVIEW";
export type DocumentType = "PASSPORT" | "BANK_STATEMENT" | "INCOME_PROOF" | "OTHER";
export type RiskBand = "LOW" | "MEDIUM" | "HIGH";
export type LoanPurpose =
  | "PERSONAL"
  | "AUTO"
  | "MORTGAGE"
  | "EDUCATION"
  | "BUSINESS"
  | "MEDICAL"
  | "OTHER";
export type EducationLevel =
  | "NONE"
  | "SECONDARY"
  | "VOCATIONAL"
  | "BACHELOR"
  | "MASTER"
  | "DOCTORATE"
  | "OTHER";

export interface UserPublic {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: UserPublic;
}

export interface ApplicantProfile {
  id: number;
  user_id: number;
  phone: string;
  address: string;
  age: number;
  dependents_count: number;
  employment_status: string;
  created_at: string;
  updated_at: string;
}

export interface Application {
  id: number;
  applicant_id: number;
  status: ApplicationStatus;
  requested_amount: number;
  requested_term_months: number;
  income: number;
  other_income: number;
  expenses: number;
  housing_cost: number;
  monthly_debt_payments: number;
  existing_loans_count: number;
  delinquency_count: number;
  prior_defaults_count: number;
  credit_history_length_months: number;
  average_payment_delay_days: number;
  bureau_score_mock: number;
  job_tenure_months: number;
  banking_relationship_months: number;
  collateral_value: number;
  has_guarantor: boolean;
  loan_purpose: LoanPurpose;
  education_level: EducationLevel;
  repeated_application_flag: boolean;
  passport_series: string;
  passport_number: string;
  passport_issued_by: string;
  passport_issued_date: string;
  passport_department_code: string;
  created_at: string;
  updated_at: string;
  submitted_at: string | null;
}

export interface Decision {
  id: number;
  application_id: number;
  decision: DecisionType;
  reason_codes: string[];
  reason_details: string | null;
  model_version: string;
  decided_by_user_id: number | null;
  created_at: string;
}

export interface ScoreResult {
  id: number;
  application_id: number;
  pd: number;
  score: number;
  risk_band: RiskBand;
  model_version: string;
  created_at: string;
}

export interface FeatureSnapshot {
  id: number;
  application_id: number;
  features: Record<string, number | boolean>;
  model_version: string;
  created_at: string;
}

export interface DocumentRecord {
  id: number;
  application_id: number;
  document_type: DocumentType;
  original_filename: string;
  stored_filename: string;
  content_type: string;
  application_line_key: string;
  is_signed: boolean;
  created_at: string;
}

export interface AdminApplicationView {
  application_id: number;
  applicant_id: number;
  status: ApplicationStatus;
  requested_amount: number;
  requested_term_months: number;
  created_at: string;
  latest_decision: DecisionType | null;
  latest_decision_at: string | null;
}

export interface AdminApplicationDetail {
  application: Application;
  latest_decision: Decision | null;
  latest_score_result: ScoreResult | null;
  latest_feature_snapshot: FeatureSnapshot | null;
  documents: DocumentRecord[];
  audit_logs: AuditLogView[];
}

export interface AuditLogView {
  id: number;
  actor_user_id: number | null;
  action: string;
  entity_name: string;
  entity_id: string;
  details: Record<string, unknown>;
  created_at: string;
}
