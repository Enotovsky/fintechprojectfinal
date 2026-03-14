import Link from "next/link";

export default function HomePage() {
  return (
    <main className="container-page space-y-6">
      <h1 className="text-3xl font-semibold">Credit Scoring Platform</h1>
      <p className="text-slate-600">
        Production-minded MVP for credit application submission, scoring, and risk decisioning.
      </p>

      <div className="grid gap-3 sm:grid-cols-3">
        <Link className="card hover:border-slate-400" href="/login">
          <h2 className="font-semibold">Login / Register</h2>
          <p className="text-sm text-slate-600">Authenticate as applicant or manager role.</p>
        </Link>
        <Link className="card hover:border-slate-400" href="/applicant">
          <h2 className="font-semibold">Applicant Workspace</h2>
          <p className="text-sm text-slate-600">Manage profile, applications, documents, and decisions.</p>
        </Link>
        <Link className="card hover:border-slate-400" href="/admin">
          <h2 className="font-semibold">Admin Dashboard</h2>
          <p className="text-sm text-slate-600">Inspect applications, latest decisions, and audit logs.</p>
        </Link>
      </div>
    </main>
  );
}
