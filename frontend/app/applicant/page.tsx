"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { ChangeEvent, useEffect, useMemo, useState } from "react";

import { applicationApi, applicantApi, decisionApi, documentApi } from "@/lib/services";
import { DocumentType } from "@/lib/types";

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
  const [documentType, setDocumentType] = useState<DocumentType>("PASSPORT");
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

  const createDefaultApplication = useMutation({
    mutationFn: () =>
      applicationApi.create({
        requested_amount: 10000,
        requested_term_months: 24,
        income: 3000,
        expenses: 1200,
        existing_loans_count: 1,
        delinquency_count: 0,
        prior_defaults_count: 0,
        credit_history_length_months: 36,
        average_payment_delay_days: 2,
        bureau_score_mock: 690,
        repeated_application_flag: false,
      }),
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
            onClick={() => createDefaultApplication.mutate()}
            type="button"
          >
            Create Demo Application
          </button>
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
                    disabled={app.status !== "DRAFT"}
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
              <input className="rounded border p-2" onChange={onFileChange} type="file" />
              <button
                className="rounded bg-slate-900 px-3 py-2 text-sm text-white"
                disabled={!selectedFile}
                onClick={() => uploadDocument.mutate()}
                type="button"
              >
                Upload
              </button>
            </div>
            {documentsQuery.data?.length ? (
              <div className="space-y-2">
                {documentsQuery.data.map((document) => (
                  <div className="rounded border p-2 text-sm" key={document.id}>
                    <p>
                      {document.document_type}: {document.original_filename}
                    </p>
                  </div>
                ))}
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
