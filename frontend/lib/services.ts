import { api } from "@/lib/api";
import {
  AdminApplicationDetail,
  AdminApplicationView,
  ApplicantProfile,
  Application,
  AuditLogView,
  Decision,
  DocumentRecord,
  EducationLevel,
  LoanPurpose,
  TokenResponse,
} from "@/lib/types";

export interface LoginPayload {
  email: string;
  password: string;
}

export interface RegisterPayload {
  email: string;
  full_name: string;
  password: string;
}

export interface ApplicantPayload {
  phone: string;
  address: string;
  age: number;
  dependents_count: number;
  employment_status: string;
}

export interface ApplicationPayload {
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
}

export const authApi = {
  login: async (payload: LoginPayload): Promise<TokenResponse> => {
    const response = await api.post<TokenResponse>("/auth/login", payload);
    return response.data;
  },
  register: async (payload: RegisterPayload): Promise<TokenResponse> => {
    const response = await api.post<TokenResponse>("/auth/register", payload);
    return response.data;
  },
};

export const applicantApi = {
  getProfile: async (): Promise<ApplicantProfile> => {
    const response = await api.get<ApplicantProfile>("/applicants/me");
    return response.data;
  },
  createProfile: async (payload: ApplicantPayload): Promise<ApplicantProfile> => {
    const response = await api.post<ApplicantProfile>("/applicants/me", payload);
    return response.data;
  },
  updateProfile: async (payload: Partial<ApplicantPayload>): Promise<ApplicantProfile> => {
    const response = await api.patch<ApplicantProfile>("/applicants/me", payload);
    return response.data;
  },
};

export const applicationApi = {
  listMy: async (): Promise<Application[]> => {
    const response = await api.get<Application[]>("/applications/me");
    return response.data;
  },
  create: async (payload: ApplicationPayload): Promise<Application> => {
    const response = await api.post<Application>("/applications/me", payload);
    return response.data;
  },
  submit: async (applicationId: number): Promise<Application> => {
    const response = await api.post<Application>(`/applications/me/${applicationId}/submit`);
    return response.data;
  },
  remove: async (applicationId: number): Promise<void> => {
    await api.delete(`/applications/me/${applicationId}`);
  },
};

export const decisionApi = {
  evaluate: async (applicationId: number): Promise<Decision> => {
    const response = await api.post<Decision>(`/decisions/evaluate/${applicationId}`);
    return response.data;
  },
  listByApplication: async (applicationId: number): Promise<Decision[]> => {
    const response = await api.get<Decision[]>(`/decisions/${applicationId}`);
    return response.data;
  },
  manual: async (
    applicationId: number,
    payload: { decision: Decision["decision"]; reason_details: string },
  ): Promise<Decision> => {
    const response = await api.post<Decision>(`/decisions/manual/${applicationId}`, payload);
    return response.data;
  },
};

export const documentApi = {
  listByApplication: async (applicationId: number): Promise<DocumentRecord[]> => {
    const response = await api.get<DocumentRecord[]>(`/documents/me/${applicationId}`);
    return response.data;
  },
  upload: async (payload: {
    applicationId: number;
    documentType: DocumentRecord["document_type"];
    applicationLineKey: string;
    isSigned: boolean;
    file: File;
  }): Promise<DocumentRecord> => {
    const formData = new FormData();
    formData.append("application_id", String(payload.applicationId));
    formData.append("document_type", payload.documentType);
    formData.append("application_line_key", payload.applicationLineKey);
    formData.append("is_signed", String(payload.isSigned));
    formData.append("file", payload.file);

    const response = await api.post<DocumentRecord>("/documents/me/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return response.data;
  },
};

export const adminApi = {
  listApplications: async (): Promise<AdminApplicationView[]> => {
    const response = await api.get<AdminApplicationView[]>("/admin/applications");
    return response.data;
  },
  getApplicationDetail: async (applicationId: number): Promise<AdminApplicationDetail> => {
    const response = await api.get<AdminApplicationDetail>(`/admin/applications/${applicationId}`);
    return response.data;
  },
  listAuditLogs: async (): Promise<AuditLogView[]> => {
    const response = await api.get<AuditLogView[]>("/admin/audit-logs");
    return response.data;
  },
};
