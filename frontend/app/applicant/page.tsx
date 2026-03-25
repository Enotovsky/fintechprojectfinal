"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { ChangeEvent, useEffect, useMemo, useState } from "react";

import { applicationApi, applicantApi, decisionApi, documentApi } from "@/lib/services";
import { DocumentType, EducationLevel, LoanPurpose } from "@/lib/types";

const LOAN_PURPOSE_OPTIONS: LoanPurpose[] = [
  "PERSONAL",
  "AUTO",
  "MORTGAGE",
  "EDUCATION",
  "BUSINESS",
  "MEDICAL",
  "OTHER",
];

const EDUCATION_LEVEL_OPTIONS: EducationLevel[] = [
  "NONE",
  "SECONDARY",
  "VOCATIONAL",
  "BACHELOR",
  "MASTER",
  "DOCTORATE",
  "OTHER",
];

const REQUIRED_SIGNED_LINES = [
  { key: "requested_amount", label: "Requested amount" },
  { key: "requested_term_months", label: "Term (months)" },
  { key: "income", label: "Monthly income" },
  { key: "other_income", label: "Other income" },
  { key: "expenses", label: "Monthly expenses" },
  { key: "housing_cost", label: "Housing cost" },
  { key: "monthly_debt_payments", label: "Debt payments" },
  { key: "existing_loans_count", label: "Existing loans" },
  { key: "delinquency_count", label: "Delinquencies" },
  { key: "prior_defaults_count", label: "Prior defaults" },
  { key: "credit_history_length_months", label: "Credit history (months)" },
  { key: "average_payment_delay_days", label: "Payment delay (days)" },
  { key: "bureau_score_mock", label: "Bureau score" },
  { key: "job_tenure_months", label: "Job tenure (months)" },
  { key: "banking_relationship_months", label: "Bank relationship (months)" },
  { key: "collateral_value", label: "Collateral value" },
  { key: "has_guarantor", label: "Has guarantor" },
  { key: "loan_purpose", label: "Loan purpose" },
  { key: "education_level", label: "Education level" },
  { key: "repeated_application_flag", label: "Repeated application" },
  { key: "passport_series", label: "Passport series" },
  { key: "passport_number", label: "Passport number" },
  { key: "passport_issued_by", label: "Passport issued by" },
  { key: "passport_issued_date", label: "Passport issued date" },
  { key: "passport_department_code", label: "Passport department code" },
] as const;

type NumericApplicationField =
  | "requested_amount"
  | "requested_term_months"
  | "income"
  | "other_income"
  | "expenses"
  | "housing_cost"
  | "monthly_debt_payments"
  | "existing_loans_count"
  | "delinquency_count"
  | "prior_defaults_count"
  | "credit_history_length_months"
  | "average_payment_delay_days"
  | "bureau_score_mock"
  | "job_tenure_months"
  | "banking_relationship_months"
  | "collateral_value";

export default function ApplicantPage() {
  const queryClient = useQueryClient();
  const [selectedApplicationId, setSelectedApplicationId] = useState<number | null>(null);
  const [profileForm, setProfileForm] = useState({
    phone: "+79990000000",
    address: "Moscow, Demo street 1",
    age: 30,
    dependents_count: 0,
    employment_status: "EMPLOYED",
  });
  const [applicationForm, setApplicationForm] = useState({
    requested_amount: 10000,
    requested_term_months: 24,
    income: 3000,
    other_income: 0,
    expenses: 1200,
    housing_cost: 600,
    monthly_debt_payments: 250,
    existing_loans_count: 1,
    delinquency_count: 0,
    prior_defaults_count: 0,
    credit_history_length_months: 36,
    average_payment_delay_days: 2,
    bureau_score_mock: 690,
    job_tenure_months: 24,
    banking_relationship_months: 48,
    collateral_value: 15000,
    has_guarantor: false,
    loan_purpose: "PERSONAL" as LoanPurpose,
    education_level: "BACHELOR" as EducationLevel,
    repeated_application_flag: false,
    passport_series: "4510",
    passport_number: "123456",
    passport_issued_by: "MVD Moscow",
    passport_issued_date: "2018-05-20",
    passport_department_code: "770-001",
  });
  const [documentType, setDocumentType] = useState<DocumentType>("PASSPORT");
  const [selectedLineKey, setSelectedLineKey] = useState<string>(REQUIRED_SIGNED_LINES[0].key);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const profileQuery = useQuery({
    queryKey: ["applicant-profile"],
    queryFn: applicantApi.getProfile,
    retry: false,
  });

  const applicationsQuery = useQuery({
    queryKey: ["my-applications"],
    queryFn: applicationApi.listMy,
  });

  const decisionsQuery = useQuery({
    queryKey: ["application-decisions", selectedApplicationId],
    queryFn: () => decisionApi.listByApplication(selectedApplicationId as number),
    enabled: selectedApplicationId !== null,
  });

  const documentsQuery = useQuery({
    queryKey: ["application-documents", selectedApplicationId],
    queryFn: () => documentApi.listByApplication(selectedApplicationId as number),
    enabled: selectedApplicationId !== null,
  });

  const selectedApplication = useMemo(
    () => applicationsQuery.data?.find((app) => app.id === selectedApplicationId) ?? null,
    [applicationsQuery.data, selectedApplicationId],
  );

  const signedLineKeys = useMemo(
    () => new Set((documentsQuery.data ?? []).filter((item) => item.is_signed).map((item) => item.application_line_key)),
    [documentsQuery.data],
  );

  const missingRequiredLines = useMemo(
    () => REQUIRED_SIGNED_LINES.filter((line) => !signedLineKeys.has(line.key)),
    [signedLineKeys],
  );

  const isAllRequiredLinesSigned = missingRequiredLines.length === 0;

  useEffect(() => {
    if (!profileQuery.data) {
      return;
    }

    setProfileForm({
      phone: profileQuery.data.phone,
      address: profileQuery.data.address,
      age: profileQuery.data.age,
      dependents_count: profileQuery.data.dependents_count,
      employment_status: profileQuery.data.employment_status,
    });
  }, [profileQuery.data]);

  const createApplication = useMutation({
    mutationFn: () => applicationApi.create(applicationForm),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["my-applications"] }),
  });

  const saveProfile = useMutation({
    mutationFn: async () => {
      if (profileQuery.data) {
        return applicantApi.updateProfile(profileForm);
      }
      return applicantApi.createProfile(profileForm);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["applicant-profile"] }),
  });

  const submitApplication = useMutation({
    mutationFn: applicationApi.submit,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["my-applications"] }),
  });

  const evaluateApplication = useMutation({
    mutationFn: decisionApi.evaluate,
    onSuccess: (_, applicationId) => {
      setSelectedApplicationId(applicationId);
      queryClient.invalidateQueries({ queryKey: ["application-decisions", applicationId] });
      queryClient.invalidateQueries({ queryKey: ["my-applications"] });
    },
  });

  const deleteApplication = useMutation({
    mutationFn: applicationApi.remove,
    onSuccess: () => {
      setSelectedApplicationId(null);
      queryClient.invalidateQueries({ queryKey: ["my-applications"] });
    },
  });

  const uploadDocument = useMutation({
    mutationFn: async () => {
      if (!selectedApplicationId || !selectedFile) {
        throw new Error("Application and file are required");
      }

      return documentApi.upload({
        applicationId: selectedApplicationId,
        documentType,
        applicationLineKey: selectedLineKey,
        isSigned: true,
        file: selectedFile,
      });
    },
    onSuccess: () => {
      setSelectedFile(null);
      queryClient.invalidateQueries({ queryKey: ["application-documents", selectedApplicationId] });
    },
  });

  const onFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    setSelectedFile(event.target.files?.[0] ?? null);
  };

  const setNonNegativeNumber = (field: NumericApplicationField, raw: string) => {
    const value = Number(raw);
    setApplicationForm((current) => ({
      ...current,
      [field]: Number.isFinite(value) ? Math.max(0, value) : 0,
    }));
  };

  return (
    <main className="container-page space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Applicant Workspace</h1>
        <Link className="rounded border px-3 py-2 text-sm" href="/">
          Back to Home
        </Link>
      </div>

      <section className="card space-y-3">
        <h2 className="text-lg font-semibold">Profile</h2>
        {profileQuery.isLoading ? <p>Loading profile...</p> : null}
        <div className="grid gap-2 sm:grid-cols-2">
          <input
            className="rounded border p-2"
            value={profileForm.phone}
            onChange={(event) => setProfileForm((current) => ({ ...current, phone: event.target.value }))}
            placeholder="Phone"
          />
          <input
            className="rounded border p-2"
            value={profileForm.employment_status}
            onChange={(event) =>
              setProfileForm((current) => ({ ...current, employment_status: event.target.value }))
            }
            placeholder="Employment status"
          />
          <input
            className="rounded border p-2 sm:col-span-2"
            value={profileForm.address}
            onChange={(event) => setProfileForm((current) => ({ ...current, address: event.target.value }))}
            placeholder="Address"
          />
          <input
            className="rounded border p-2"
            value={profileForm.age}
            onChange={(event) =>
              setProfileForm((current) => ({ ...current, age: Number(event.target.value) || 0 }))
            }
            placeholder="Age"
            type="number"
          />
          <input
            className="rounded border p-2"
            value={profileForm.dependents_count}
            onChange={(event) =>
              setProfileForm((current) => ({
                ...current,
                dependents_count: Number(event.target.value) || 0,
              }))
            }
            placeholder="Dependents"
            type="number"
          />
        </div>
        {profileQuery.isError ? <p className="text-sm text-amber-700">Profile not found yet. Fill it below.</p> : null}
        {profileQuery.data ? <p className="text-sm text-slate-700">Profile is saved and can be updated here.</p> : null}
        <button
          className="rounded bg-slate-900 px-3 py-2 text-sm text-white"
          onClick={() => saveProfile.mutate()}
          type="button"
        >
          {profileQuery.data ? "Update Profile" : "Create Profile"}
        </button>
      </section>

      <section className="card space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold">Applications</h2>
          <button
            className="rounded bg-slate-900 px-3 py-2 text-sm text-white"
            onClick={() => createApplication.mutate()}
            type="button"
          >
            Create Application
          </button>
        </div>

        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.requested_amount}
            onChange={(event) => setNonNegativeNumber("requested_amount", event.target.value)}
            placeholder="Requested amount"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.requested_term_months}
            onChange={(event) => setNonNegativeNumber("requested_term_months", event.target.value)}
            placeholder="Term (months)"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.income}
            onChange={(event) => setNonNegativeNumber("income", event.target.value)}
            placeholder="Monthly income"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.other_income}
            onChange={(event) => setNonNegativeNumber("other_income", event.target.value)}
            placeholder="Other income"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.expenses}
            onChange={(event) => setNonNegativeNumber("expenses", event.target.value)}
            placeholder="Monthly expenses"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.housing_cost}
            onChange={(event) => setNonNegativeNumber("housing_cost", event.target.value)}
            placeholder="Housing cost"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.monthly_debt_payments}
            onChange={(event) => setNonNegativeNumber("monthly_debt_payments", event.target.value)}
            placeholder="Debt payments"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.existing_loans_count}
            onChange={(event) => setNonNegativeNumber("existing_loans_count", event.target.value)}
            placeholder="Existing loans"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.delinquency_count}
            onChange={(event) => setNonNegativeNumber("delinquency_count", event.target.value)}
            placeholder="Delinquencies"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.prior_defaults_count}
            onChange={(event) => setNonNegativeNumber("prior_defaults_count", event.target.value)}
            placeholder="Prior defaults"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.credit_history_length_months}
            onChange={(event) => setNonNegativeNumber("credit_history_length_months", event.target.value)}
            placeholder="Credit history (months)"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.average_payment_delay_days}
            onChange={(event) => setNonNegativeNumber("average_payment_delay_days", event.target.value)}
            placeholder="Payment delay (days)"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.bureau_score_mock}
            onChange={(event) => setNonNegativeNumber("bureau_score_mock", event.target.value)}
            placeholder="Bureau score"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.job_tenure_months}
            onChange={(event) => setNonNegativeNumber("job_tenure_months", event.target.value)}
            placeholder="Job tenure (months)"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.banking_relationship_months}
            onChange={(event) => setNonNegativeNumber("banking_relationship_months", event.target.value)}
            placeholder="Bank relationship (months)"
          />
          <input
            className="rounded border p-2"
            type="number"
            value={applicationForm.collateral_value}
            onChange={(event) => setNonNegativeNumber("collateral_value", event.target.value)}
            placeholder="Collateral value"
          />
          <input
            className="rounded border p-2"
            value={applicationForm.passport_series}
            onChange={(event) =>
              setApplicationForm((current) => ({ ...current, passport_series: event.target.value }))
            }
            placeholder="Passport series"
          />
          <input
            className="rounded border p-2"
            value={applicationForm.passport_number}
            onChange={(event) =>
              setApplicationForm((current) => ({ ...current, passport_number: event.target.value }))
            }
            placeholder="Passport number"
          />
          <input
            className="rounded border p-2"
            value={applicationForm.passport_department_code}
            onChange={(event) =>
              setApplicationForm((current) => ({ ...current, passport_department_code: event.target.value }))
            }
            placeholder="Passport department code"
          />
          <input
            className="rounded border p-2 lg:col-span-2"
            value={applicationForm.passport_issued_by}
            onChange={(event) =>
              setApplicationForm((current) => ({ ...current, passport_issued_by: event.target.value }))
            }
            placeholder="Passport issued by"
          />
          <input
            className="rounded border p-2"
            type="date"
            value={applicationForm.passport_issued_date}
            onChange={(event) =>
              setApplicationForm((current) => ({ ...current, passport_issued_date: event.target.value }))
            }
            placeholder="Passport issued date"
          />
          <select
            className="rounded border p-2"
            value={applicationForm.loan_purpose}
            onChange={(event) =>
              setApplicationForm((current) => ({
                ...current,
                loan_purpose: event.target.value as LoanPurpose,
              }))
            }
          >
            {LOAN_PURPOSE_OPTIONS.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
          <select
            className="rounded border p-2"
            value={applicationForm.education_level}
            onChange={(event) =>
              setApplicationForm((current) => ({
                ...current,
                education_level: event.target.value as EducationLevel,
              }))
            }
          >
            {EDUCATION_LEVEL_OPTIONS.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
          <label className="flex items-center gap-2 rounded border p-2 text-sm">
            <input
              type="checkbox"
              checked={applicationForm.has_guarantor}
              onChange={(event) =>
                setApplicationForm((current) => ({ ...current, has_guarantor: event.target.checked }))
              }
            />
            Has guarantor
          </label>
          <label className="flex items-center gap-2 rounded border p-2 text-sm">
            <input
              type="checkbox"
              checked={applicationForm.repeated_application_flag}
              onChange={(event) =>
                setApplicationForm((current) => ({
                  ...current,
                  repeated_application_flag: event.target.checked,
                }))
              }
            />
            Repeated application
          </label>
        </div>

        {applicationsQuery.isLoading ? <p>Loading applications...</p> : null}
        {applicationsQuery.data ? (
          <div className="space-y-2">
            {applicationsQuery.data.map((app) => (
              <div className="rounded border p-3" key={app.id}>
                <p className="font-medium">Application #{app.id}</p>
                <p className="text-sm text-slate-600">
                  Amount {app.requested_amount} | Status {app.status}
                </p>
                {selectedApplicationId === app.id ? (
                  <p className="mt-1 text-xs text-slate-600">
                    Signed lines uploaded: {REQUIRED_SIGNED_LINES.length - missingRequiredLines.length}/
                    {REQUIRED_SIGNED_LINES.length}
                  </p>
                ) : null}
                <div className="mt-2 flex flex-wrap gap-2">
                  <button
                    className="rounded border px-2 py-1 text-sm"
                    onClick={() => setSelectedApplicationId(app.id)}
                    type="button"
                  >
                    Select
                  </button>
                  <button
                    className="rounded border px-2 py-1 text-sm"
                    disabled={
                      app.status !== "DRAFT" ||
                      (selectedApplicationId === app.id && documentsQuery.isSuccess && !isAllRequiredLinesSigned)
                    }
                    onClick={() => submitApplication.mutate(app.id)}
                    type="button"
                  >
                    Submit
                  </button>
                  <button
                    className="rounded border px-2 py-1 text-sm"
                    disabled={app.status !== "SUBMITTED"}
                    onClick={() => evaluateApplication.mutate(app.id)}
                    type="button"
                  >
                    Evaluate
                  </button>
                  <button
                    className="rounded border px-2 py-1 text-sm"
                    disabled={app.status !== "DRAFT"}
                    onClick={() => deleteApplication.mutate(app.id)}
                    type="button"
                  >
                    Delete
                  </button>
                </div>
                {selectedApplicationId === app.id && documentsQuery.isSuccess && !isAllRequiredLinesSigned ? (
                  <p className="mt-2 text-xs text-amber-700">
                    Submit is disabled: upload signed files for each line in Documents section first.
                  </p>
                ) : null}
              </div>
            ))}
          </div>
        ) : null}
      </section>

      <section className="card space-y-3">
        <h2 className="text-lg font-semibold">Documents</h2>
        {selectedApplication ? (
          <>
            <p className="text-sm text-slate-600">Upload documents for application #{selectedApplication.id}</p>
            <p className="text-sm text-slate-700">
              Requirement: every application line must have a signed uploaded file before submission.
            </p>
            <div className="flex flex-col gap-2 sm:flex-row">
              <select
                className="rounded border p-2"
                onChange={(event) => setDocumentType(event.target.value as DocumentType)}
                value={documentType}
              >
                <option value="PASSPORT">Passport</option>
                <option value="BANK_STATEMENT">Bank Statement</option>
                <option value="INCOME_PROOF">Income Proof</option>
                <option value="OTHER">Other</option>
              </select>
              <select
                className="rounded border p-2"
                onChange={(event) => setSelectedLineKey(event.target.value)}
                value={selectedLineKey}
              >
                {REQUIRED_SIGNED_LINES.map((line) => (
                  <option key={line.key} value={line.key}>
                    {line.label}
                  </option>
                ))}
              </select>
              <input className="rounded border p-2" onChange={onFileChange} type="file" />
              <button
                className="rounded bg-slate-900 px-3 py-2 text-sm text-white"
                disabled={!selectedFile}
                onClick={() => uploadDocument.mutate()}
                type="button"
              >
                Upload Signed File
              </button>
            </div>
            {documentsQuery.data?.length ? (
              <div className="space-y-2">
                {documentsQuery.data.map((document) => (
                  <div className="rounded border p-2 text-sm" key={document.id}>
                    <p>
                      {document.document_type}: {document.original_filename}
                    </p>
                    <p className="text-xs text-slate-600">
                      Line: {document.application_line_key} | Signed: {document.is_signed ? "Yes" : "No"}
                    </p>
                  </div>
                ))}
                {missingRequiredLines.length ? (
                  <div className="rounded border border-amber-300 bg-amber-50 p-2 text-xs text-amber-800">
                    Missing signed lines: {missingRequiredLines.map((item) => item.label).join(", ")}
                  </div>
                ) : (
                  <div className="rounded border border-emerald-300 bg-emerald-50 p-2 text-xs text-emerald-700">
                    All required lines have signed uploads. Submission is allowed.
                  </div>
                )}
              </div>
            ) : (
              <p className="text-sm text-slate-500">No documents uploaded yet.</p>
            )}
          </>
        ) : (
          <p className="text-sm text-slate-500">Select an application to manage documents.</p>
        )}
      </section>

      <section className="card space-y-3">
        <h2 className="text-lg font-semibold">Decisions</h2>
        {selectedApplicationId ? <p className="text-sm">Application #{selectedApplicationId}</p> : null}
        {decisionsQuery.isLoading ? <p>Loading decisions...</p> : null}
        {decisionsQuery.data?.length ? (
          <div className="space-y-2">
            {decisionsQuery.data.map((decision) => (
              <div className="rounded border p-2 text-sm" key={decision.id}>
                <p>
                  <strong>{decision.decision}</strong> | {decision.model_version}
                </p>
                <p>Reasons: {decision.reason_codes.join(", ")}</p>
                {decision.reason_details ? <p>Details: {decision.reason_details}</p> : null}
              </div>
            ))}
          </div>
        ) : (
          <p className="text-sm text-slate-500">No decisions yet.</p>
        )}
      </section>
    </main>
  );
}
