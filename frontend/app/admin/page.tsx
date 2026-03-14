"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useState } from "react";

import { adminApi, decisionApi } from "@/lib/services";
import { DecisionType } from "@/lib/types";

export default function AdminPage() {
  const queryClient = useQueryClient();
  const [selectedApplicationId, setSelectedApplicationId] = useState<number | null>(null);
  const [manualDecision, setManualDecision] = useState<DecisionType>("MANUAL_REVIEW");
  const [manualReason, setManualReason] = useState("Requires manual underwriting review.");

  const applicationsQuery = useQuery({
    queryKey: ["admin-applications"],
    queryFn: adminApi.listApplications,
  });

  const detailQuery = useQuery({
    queryKey: ["admin-application-detail", selectedApplicationId],
    queryFn: () => adminApi.getApplicationDetail(selectedApplicationId as number),
    enabled: selectedApplicationId !== null,
  });

  const auditQuery = useQuery({
    queryKey: ["admin-audit"],
    queryFn: adminApi.listAuditLogs,
  });

  const manualDecisionMutation = useMutation({
    mutationFn: () =>
      decisionApi.manual(selectedApplicationId as number, {
        decision: manualDecision,
        reason_details: manualReason,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-applications"] });
      queryClient.invalidateQueries({ queryKey: ["admin-application-detail", selectedApplicationId] });
      queryClient.invalidateQueries({ queryKey: ["admin-audit"] });
    },
  });

  return (
    <main className="container-page space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Admin Dashboard</h1>
        <Link className="rounded border px-3 py-2 text-sm" href="/">
          Back to Home
        </Link>
      </div>

      <section className="card space-y-3">
        <h2 className="text-lg font-semibold">Applications Overview</h2>
        {applicationsQuery.isLoading ? <p>Loading applications...</p> : null}
        {applicationsQuery.isError ? <p className="text-red-600">Failed to load applications.</p> : null}
        {applicationsQuery.data ? (
          <div className="overflow-x-auto">
            <table className="min-w-full text-sm">
              <thead>
                <tr className="border-b text-left">
                  <th className="py-2">Application ID</th>
                  <th>Applicant ID</th>
                  <th>Status</th>
                  <th>Amount</th>
                  <th>Latest Decision</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {applicationsQuery.data.map((row) => (
                  <tr className="border-b" key={row.application_id}>
                    <td className="py-2">{row.application_id}</td>
                    <td>{row.applicant_id}</td>
                    <td>{row.status}</td>
                    <td>{row.requested_amount}</td>
                    <td>{row.latest_decision ?? "-"}</td>
                    <td>
                      <button
                        className="rounded border px-2 py-1"
                        onClick={() => setSelectedApplicationId(row.application_id)}
                        type="button"
                      >
                        Open
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : null}
      </section>

      <section className="card space-y-3">
        <h2 className="text-lg font-semibold">Application Review</h2>
        {!selectedApplicationId ? (
          <p className="text-sm text-slate-500">Choose an application from the table above.</p>
        ) : null}
        {detailQuery.isLoading ? <p>Loading application detail...</p> : null}
        {detailQuery.data ? (
          <div className="space-y-4 text-sm">
            <div className="grid gap-3 sm:grid-cols-3">
              <div className="rounded border p-3">
                <p className="font-medium">Application</p>
                <p>ID: {detailQuery.data.application.id}</p>
                <p>Status: {detailQuery.data.application.status}</p>
                <p>Amount: {detailQuery.data.application.requested_amount}</p>
              </div>
              <div className="rounded border p-3">
                <p className="font-medium">Latest Score</p>
                <p>PD: {detailQuery.data.latest_score_result?.pd ?? "-"}</p>
                <p>Score: {detailQuery.data.latest_score_result?.score ?? "-"}</p>
                <p>Risk band: {detailQuery.data.latest_score_result?.risk_band ?? "-"}</p>
              </div>
              <div className="rounded border p-3">
                <p className="font-medium">Latest Decision</p>
                <p>{detailQuery.data.latest_decision?.decision ?? "-"}</p>
                <p>{detailQuery.data.latest_decision?.reason_codes.join(", ") ?? "-"}</p>
              </div>
            </div>

            <div className="rounded border p-3">
              <p className="mb-2 font-medium">Latest Features</p>
              <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
                {Object.entries(detailQuery.data.latest_feature_snapshot?.features ?? {}).map(([key, value]) => (
                  <div className="rounded bg-slate-50 px-2 py-1" key={key}>
                    {key}: {String(value)}
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded border p-3">
              <p className="mb-2 font-medium">Documents</p>
              {detailQuery.data.documents.length ? (
                detailQuery.data.documents.map((document) => (
                  <p key={document.id}>
                    {document.document_type}: {document.original_filename}
                  </p>
                ))
              ) : (
                <p>No documents.</p>
              )}
            </div>

            <div className="space-y-2 rounded border p-3">
              <p className="font-medium">Manual Review Action</p>
              <div className="flex flex-col gap-2 sm:flex-row">
                <select
                  className="rounded border p-2"
                  onChange={(event) => setManualDecision(event.target.value as DecisionType)}
                  value={manualDecision}
                >
                  <option value="MANUAL_REVIEW">MANUAL_REVIEW</option>
                  <option value="APPROVE">APPROVE</option>
                  <option value="REJECT">REJECT</option>
                </select>
                <input
                  className="min-w-0 flex-1 rounded border p-2"
                  onChange={(event) => setManualReason(event.target.value)}
                  value={manualReason}
                />
                <button
                  className="rounded bg-slate-900 px-3 py-2 text-white"
                  onClick={() => manualDecisionMutation.mutate()}
                  type="button"
                >
                  Save Manual Decision
                </button>
              </div>
            </div>

            <div className="rounded border p-3">
              <p className="mb-2 font-medium">Application Audit Trail</p>
              <div className="space-y-2">
                {detailQuery.data.audit_logs.map((log) => (
                  <div className="rounded border p-2" key={log.id}>
                    <p>{log.action}</p>
                    <p className="text-slate-600">{new Date(log.created_at).toLocaleString()}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        ) : null}
      </section>

      <section className="card space-y-3">
        <h2 className="text-lg font-semibold">Recent Audit Logs</h2>
        {auditQuery.isLoading ? <p>Loading audit logs...</p> : null}
        {auditQuery.isError ? <p className="text-red-600">Failed to load audit logs.</p> : null}
        {auditQuery.data ? (
          <div className="space-y-2">
            {auditQuery.data.slice(0, 30).map((log) => (
              <div className="rounded border p-2 text-sm" key={log.id}>
                <p>
                  <strong>{log.action}</strong> on {log.entity_name}#{log.entity_id}
                </p>
                <p className="text-slate-600">{new Date(log.created_at).toLocaleString()}</p>
              </div>
            ))}
          </div>
        ) : null}
      </section>
    </main>
  );
}
