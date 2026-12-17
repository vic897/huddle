/* eslint-disable react-hooks/set-state-in-effect */
"use client";

import { useEffect, useState, useCallback } from "react";
import {
  adminService,
  adminInstitutionService,
  adminFileSafetyService,
  AdminReport,
  PendingInstitutionUser,
  AdminPendingFile,
  AdminPendingVersion,
} from "@/lib/api";
import { isLoggedIn } from "@/lib/auth";
import { useRouter } from "next/navigation";
import Link from "next/link";
import {
  ShieldAlert,
  CheckCircle,
  XCircle,
  Loader2,
  AlertTriangle,
  FolderGit2,
  User,
  Clock,
  Building2,
  FileWarning,
  ShieldCheck,
  ShieldX,
  Trash2,
  FileText,
  RefreshCw,
} from "lucide-react";

// ─── Types ────────────────────────────────────────────────────────────────────

type AdminTab = "reports" | "institutions" | "file-safety";

// ─── Shared helpers ───────────────────────────────────────────────────────────

function formatBytes(bytes: number | null): string {
  if (bytes === null || bytes === undefined) return "—";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function formatDate(iso: string | null | undefined): string {
  if (!iso) return "—";
  return new Date(iso).toLocaleString();
}

// ─── Confirmation modal ───────────────────────────────────────────────────────

interface ConfirmModalProps {
  title: string;
  description: string;
  confirmLabel: string;
  confirmClass: string;
  notesLabel?: string;
  onConfirm: (notes: string) => void;
  onCancel: () => void;
  loading: boolean;
}

function ConfirmModal({
  title,
  description,
  confirmLabel,
  confirmClass,
  notesLabel,
  onConfirm,
  onCancel,
  loading,
}: ConfirmModalProps) {
  const [notes, setNotes] = useState("");
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="bg-[#111] border border-white/15 rounded-2xl p-6 w-full max-w-md shadow-2xl">
        <h3 className="text-lg font-semibold text-white mb-2">{title}</h3>
        <p className="text-sm text-gray-400 mb-4 leading-relaxed">{description}</p>
        {notesLabel && (
          <div className="mb-4">
            <label className="block text-xs text-gray-400 mb-1">{notesLabel}</label>
            <textarea
              className="w-full bg-white/5 border border-white/10 rounded-lg p-2 text-sm text-white placeholder-gray-500 resize-none focus:outline-none focus:border-white/30"
              rows={3}
              placeholder="Optional reviewer notes…"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
            />
          </div>
        )}
        <div className="flex gap-2 justify-end">
          <button
            onClick={onCancel}
            disabled={loading}
            className="px-4 py-2 rounded-lg bg-white/5 hover:bg-white/10 text-gray-300 text-sm font-semibold transition-colors disabled:opacity-50"
          >
            Cancel
          </button>
          <button
            onClick={() => onConfirm(notes)}
            disabled={loading}
            className={`px-4 py-2 rounded-lg text-sm font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50 ${confirmClass}`}
          >
            {loading && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
            {confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
}

// ─── Safety state badge ───────────────────────────────────────────────────────

function SafetyBadge({ state }: { state: string }) {
  const map: Record<string, { label: string; cls: string }> = {
    PENDING_ASSESSMENT: {
      label: "Pending Review",
      cls: "bg-yellow-500/20 text-yellow-300 border-yellow-500/30",
    },
    CLEARED: {
      label: "Cleared",
      cls: "bg-green-500/20 text-green-300 border-green-500/30",
    },
    BLOCKED_PENDING_REVIEW: {
      label: "Blocked",
      cls: "bg-red-500/20 text-red-300 border-red-500/30",
    },
    CONFIRMED_MALICIOUS: {
      label: "Malicious",
      cls: "bg-red-700/30 text-red-200 border-red-600/40",
    },
    PERMANENTLY_REMOVED: {
      label: "Removed",
      cls: "bg-gray-500/20 text-gray-400 border-white/10",
    },
  };
  const cfg = map[state] ?? {
    label: state,
    cls: "bg-white/5 text-gray-400 border-white/10",
  };
  return (
    <span
      className={`px-2 py-0.5 rounded text-[11px] font-bold uppercase tracking-wider border ${cfg.cls}`}
    >
      {cfg.label}
    </span>
  );
}

// ─── Institution badge ────────────────────────────────────────────────────────

function InstitutionBadge({ status }: { status: string }) {
  const map: Record<string, { label: string; cls: string }> = {
    PENDING: {
      label: "Pending",
      cls: "bg-yellow-500/20 text-yellow-300 border-yellow-500/30",
    },
    VERIFIED: {
      label: "Verified",
      cls: "bg-green-500/20 text-green-300 border-green-500/30",
    },
    REJECTED: {
      label: "Rejected",
      cls: "bg-red-500/20 text-red-300 border-red-500/30",
    },
  };
  const cfg = map[status] ?? {
    label: status,
    cls: "bg-white/5 text-gray-400 border-white/10",
  };
  return (
    <span
      className={`px-2 py-0.5 rounded text-[11px] font-bold uppercase tracking-wider border ${cfg.cls}`}
    >
      {cfg.label}
    </span>
  );
}

// ─── Moderation Reports Tab ───────────────────────────────────────────────────

function ModerationTab() {
  const [reports, setReports] = useState<AdminReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionLoading, setActionLoading] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState<
    "ALL" | "PENDING" | "RESOLVED" | "DISMISSED"
  >("ALL");

  const loadReports = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await adminService.getReports();
      setReports(data || []);
    } catch (err: unknown) {
      setError(
        (err instanceof Error ? err.message : null) ||
          "Failed to load reports. Ensure you have administrator privileges."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadReports();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const handleResolve = async (id: string) => {
    setActionLoading(id);
    setActionError(null);
    try {
      const updated = await adminService.resolveReport(id);
      setReports((prev) => prev.map((r) => (r.id === id ? updated : r)));
    } catch (err: unknown) {
      setActionError(
        "Failed to resolve: " + (err instanceof Error ? err.message : "Unknown error")
      );
    } finally {
      setActionLoading(null);
    }
  };

  const handleDismiss = async (id: string) => {
    setActionLoading(id);
    setActionError(null);
    try {
      const updated = await adminService.dismissReport(id);
      setReports((prev) => prev.map((r) => (r.id === id ? updated : r)));
    } catch (err: unknown) {
      setActionError(
        "Failed to dismiss: " + (err instanceof Error ? err.message : "Unknown error")
      );
    } finally {
      setActionLoading(null);
    }
  };

  const pendingCount = reports.filter((r) => r.status === "PENDING").length;
  const resolvedCount = reports.filter((r) => r.status === "RESOLVED").length;
  const dismissedCount = reports.filter((r) => r.status === "DISMISSED").length;

  const filteredReports = reports.filter((r) => {
    if (statusFilter === "ALL") return true;
    return r.status === statusFilter;
  });

  return (
    <div>
      {/* Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
        <div className="dashboard-card p-5 rounded-xl border border-yellow-500/20 bg-yellow-500/5 flex items-center justify-between">
          <div>
            <div className="text-xs text-yellow-400/80 font-medium uppercase tracking-wider">
              Pending Action
            </div>
            <div className="text-3xl font-bold text-yellow-400 mt-1">
              {pendingCount}
            </div>
          </div>
          <AlertTriangle className="w-8 h-8 text-yellow-400/40" />
        </div>
        <div className="dashboard-card p-5 rounded-xl border border-green-500/20 bg-green-500/5 flex items-center justify-between">
          <div>
            <div className="text-xs text-green-400/80 font-medium uppercase tracking-wider">
              Resolved
            </div>
            <div className="text-3xl font-bold text-green-400 mt-1">
              {resolvedCount}
            </div>
          </div>
          <CheckCircle className="w-8 h-8 text-green-400/40" />
        </div>
        <div className="dashboard-card p-5 rounded-xl border border-white/10 bg-white/5 flex items-center justify-between">
          <div>
            <div className="text-xs text-gray-400 font-medium uppercase tracking-wider">
              Dismissed
            </div>
            <div className="text-3xl font-bold text-gray-300 mt-1">
              {dismissedCount}
            </div>
          </div>
          <XCircle className="w-8 h-8 text-gray-500/40" />
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="flex items-center gap-2 mb-6 border-b border-white/10 pb-4 overflow-x-auto hide-scrollbar">
        {(["ALL", "PENDING", "RESOLVED", "DISMISSED"] as const).map(
          (status) => (
            <button
              key={status}
              onClick={() => setStatusFilter(status)}
              className={`px-4 py-2 rounded-lg text-xs font-semibold transition-colors whitespace-nowrap ${
                statusFilter === status
                  ? "bg-white text-huddle-black"
                  : "bg-white/5 text-gray-400 hover:text-white hover:bg-white/10"
              }`}
            >
              {status === "ALL"
                ? `All (${reports.length})`
                : `${status} (${
                    status === "PENDING"
                      ? pendingCount
                      : status === "RESOLVED"
                      ? resolvedCount
                      : dismissedCount
                  })`}
            </button>
          )
        )}
      </div>

      {/* Errors */}
      {error && (
        <div className="dashboard-card p-6 rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 text-sm mb-6 flex items-center gap-3">
          <ShieldAlert className="w-6 h-6 flex-shrink-0 text-red-400" />
          <div className="flex-1">
            <div className="font-semibold text-white">Access Error</div>
            <div className="text-red-300/80 text-xs mt-0.5">{error}</div>
          </div>
          <button
            onClick={loadReports}
            className="px-3 py-1.5 rounded-lg bg-red-500/20 hover:bg-red-500/30 text-white text-xs font-semibold transition-colors"
          >
            Retry
          </button>
        </div>
      )}
      {actionError && (
        <div className="dashboard-card p-4 rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 text-sm mb-6 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-red-400 flex-shrink-0" />
            <span>{actionError}</span>
          </div>
          <button
            onClick={() => setActionError(null)}
            className="text-gray-400 hover:text-white"
          >
            <XCircle className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Content */}
      {loading ? (
        <div className="flex flex-col items-center justify-center py-24 text-gray-400 gap-3">
          <Loader2 className="w-6 h-6 animate-spin text-huddle-coral" />
          <span className="text-sm">Loading reports…</span>
        </div>
      ) : filteredReports.length === 0 ? (
        <div className="dashboard-card p-12 rounded-2xl flex flex-col items-center justify-center text-center border border-white/5">
          <CheckCircle className="w-12 h-12 text-gray-500 mb-3" />
          <h3 className="text-lg font-semibold text-white">No reports found</h3>
          <p className="text-gray-400 text-xs mt-1 max-w-sm">
            {statusFilter === "ALL"
              ? "There are currently no reports filed on the platform."
              : `There are no reports with status "${statusFilter}".`}
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {filteredReports.map((report) => (
            <div
              key={report.id}
              className="dashboard-card p-6 rounded-xl border border-white/10 flex flex-col md:flex-row md:items-center justify-between gap-4"
            >
              <div className="flex-1 min-w-0">
                <div className="flex flex-wrap items-center gap-2 mb-2">
                  <span
                    className={`px-2.5 py-0.5 rounded text-[11px] font-bold uppercase tracking-wider ${
                      report.status === "PENDING"
                        ? "bg-yellow-500/20 text-yellow-300 border border-yellow-500/30"
                        : report.status === "RESOLVED"
                        ? "bg-green-500/20 text-green-300 border border-green-500/30"
                        : "bg-gray-500/20 text-gray-400 border border-white/10"
                    }`}
                  >
                    {report.status}
                  </span>
                  <span className="px-2 py-0.5 rounded bg-white/5 border border-white/10 text-gray-300 text-xs flex items-center gap-1.5">
                    {report.projectId ? (
                      <>
                        <FolderGit2 className="w-3.5 h-3.5 text-huddle-purple" />
                        Project Report
                      </>
                    ) : (
                      <>
                        <User className="w-3.5 h-3.5 text-huddle-coral" />
                        User Report
                      </>
                    )}
                  </span>
                  <span className="text-xs text-gray-500 flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    {new Date(report.createdAt).toLocaleString()}
                  </span>
                </div>
                <div className="text-sm font-semibold text-white mb-1">
                  Reason:{" "}
                  <span className="text-huddle-coral">{report.reason}</span>
                </div>
                {report.description && (
                  <p className="text-xs text-gray-400 leading-relaxed mb-3 bg-huddle-dark/60 p-3 rounded-lg border border-white/5">
                    {report.description}
                  </p>
                )}
                <div className="flex flex-wrap items-center gap-4 text-xs text-gray-400">
                  <span>
                    Reported by:{" "}
                    <span className="text-gray-200 font-medium">
                      {report.reporterDisplayName}
                    </span>
                  </span>
                  {report.reportedDisplayName && (
                    <span>
                      Target user:{" "}
                      <span className="text-gray-200 font-medium">
                        {report.reportedDisplayName}
                      </span>
                    </span>
                  )}
                  {report.projectId && (
                    <Link
                      href={`/post/${report.projectId}`}
                      className="text-huddle-purple hover:underline flex items-center gap-1"
                    >
                      View Reported Project
                    </Link>
                  )}
                </div>
              </div>
              <div className="flex items-center gap-2 flex-shrink-0 self-end md:self-center">
                {report.status === "PENDING" && (
                  <>
                    <button
                      onClick={() => handleResolve(report.id)}
                      disabled={actionLoading === report.id}
                      className="px-4 py-2 rounded-lg bg-green-500/10 hover:bg-green-500/20 text-green-400 border border-green-500/30 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50"
                    >
                      {actionLoading === report.id ? (
                        <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      ) : (
                        <CheckCircle className="w-3.5 h-3.5" />
                      )}
                      Resolve
                    </button>
                    <button
                      onClick={() => handleDismiss(report.id)}
                      disabled={actionLoading === report.id}
                      className="px-4 py-2 rounded-lg bg-white/5 hover:bg-white/10 text-gray-300 border border-white/10 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50"
                    >
                      {actionLoading === report.id ? (
                        <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      ) : (
                        <XCircle className="w-3.5 h-3.5" />
                      )}
                      Dismiss
                    </button>
                  </>
                )}
                {report.status !== "PENDING" && (
                  <span className="text-xs text-gray-500 italic">
                    No further actions needed
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

// ─── Institution Approvals Tab ────────────────────────────────────────────────

type InstitutionConfirm = {
  userId: string;
  displayName: string | null;
  action: "verify" | "reject";
};

function InstitutionTab() {
  const [users, setUsers] = useState<PendingInstitutionUser[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionLoading, setActionLoading] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [confirm, setConfirm] = useState<InstitutionConfirm | null>(null);

  const loadUsers = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await adminInstitutionService.getPendingUsers();
      setUsers(data || []);
    } catch (err: unknown) {
      setError(
        (err instanceof Error ? err.message : null) ||
          "Failed to load pending institution reviews."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadUsers();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const executeAction = async () => {
    if (!confirm) return;
    setActionLoading(confirm.userId);
    setActionError(null);
    try {
      if (confirm.action === "verify") {
        await adminInstitutionService.verifyUser(confirm.userId);
      } else {
        await adminInstitutionService.rejectUser(confirm.userId);
      }
      // Remove from pending list after action
      setUsers((prev) => prev.filter((u) => u.userId !== confirm.userId));
    } catch (err: unknown) {
      setActionError(
        `Failed to ${confirm.action} user: ` +
          (err instanceof Error ? err.message : "Unknown error")
      );
    } finally {
      setActionLoading(null);
      setConfirm(null);
    }
  };

  return (
    <div>
      {confirm && (
        <ConfirmModal
          title={
            confirm.action === "verify"
              ? "Verify Institution Access"
              : "Reject Institution Access"
          }
          description={
            confirm.action === "verify"
              ? `Grant verified institution status to "${confirm.displayName ?? confirm.userId}"? They will gain full write access to Huddle.`
              : `Reject the institution claim for "${confirm.displayName ?? confirm.userId}"? They will be restricted from write actions.`
          }
          confirmLabel={confirm.action === "verify" ? "Verify" : "Reject"}
          confirmClass={
            confirm.action === "verify"
              ? "bg-green-500/20 hover:bg-green-500/30 text-green-300 border border-green-500/30"
              : "bg-red-500/20 hover:bg-red-500/30 text-red-300 border border-red-500/30"
          }
          onConfirm={executeAction}
          onCancel={() => setConfirm(null)}
          loading={actionLoading === confirm.userId}
        />
      )}

      {/* Summary metric */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
        <div className="dashboard-card p-5 rounded-xl border border-yellow-500/20 bg-yellow-500/5 flex items-center justify-between">
          <div>
            <div className="text-xs text-yellow-400/80 font-medium uppercase tracking-wider">
              Awaiting Review
            </div>
            <div className="text-3xl font-bold text-yellow-400 mt-1">
              {users.length}
            </div>
          </div>
          <Building2 className="w-8 h-8 text-yellow-400/40" />
        </div>
        <div className="dashboard-card p-5 rounded-xl border border-white/10 bg-white/5 flex items-center justify-between">
          <div>
            <div className="text-xs text-gray-400 font-medium uppercase tracking-wider">
              Section
            </div>
            <div className="text-sm font-semibold text-white mt-1">
              Institution Approvals
            </div>
          </div>
          <button
            onClick={loadUsers}
            className="p-2 rounded-lg bg-white/5 hover:bg-white/10 text-gray-300 transition-colors"
            title="Refresh"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Errors */}
      {error && (
        <div className="dashboard-card p-6 rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 text-sm mb-6 flex items-center gap-3">
          <ShieldAlert className="w-6 h-6 flex-shrink-0 text-red-400" />
          <div className="flex-1">
            <div className="font-semibold text-white">Error</div>
            <div className="text-red-300/80 text-xs mt-0.5">{error}</div>
          </div>
          <button
            onClick={loadUsers}
            className="px-3 py-1.5 rounded-lg bg-red-500/20 hover:bg-red-500/30 text-white text-xs font-semibold"
          >
            Retry
          </button>
        </div>
      )}
      {actionError && (
        <div className="dashboard-card p-4 rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 text-sm mb-6 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-red-400 flex-shrink-0" />
            <span>{actionError}</span>
          </div>
          <button
            onClick={() => setActionError(null)}
            className="text-gray-400 hover:text-white"
          >
            <XCircle className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Notice */}
      <div className="dashboard-card p-4 rounded-xl border border-blue-500/20 bg-blue-500/5 text-blue-300 text-xs mb-6 flex items-start gap-2">
        <ShieldAlert className="w-4 h-4 flex-shrink-0 mt-0.5 text-blue-400" />
        <span>
          Verifying a user grants them full write access to the platform.
          Reject only if the email domain does not match an eligible institution.
          Backend enforces domain allow-lists independently.
        </span>
      </div>

      {/* Content */}
      {loading ? (
        <div className="flex flex-col items-center justify-center py-24 text-gray-400 gap-3">
          <Loader2 className="w-6 h-6 animate-spin text-huddle-coral" />
          <span className="text-sm">Loading pending institution reviews…</span>
        </div>
      ) : users.length === 0 ? (
        <div className="dashboard-card p-12 rounded-2xl flex flex-col items-center justify-center text-center border border-white/5">
          <CheckCircle className="w-12 h-12 text-gray-500 mb-3" />
          <h3 className="text-lg font-semibold text-white">Queue is clear</h3>
          <p className="text-gray-400 text-xs mt-1 max-w-sm">
            There are no pending institution verification requests.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {users.map((user) => (
            <div
              key={user.userId}
              className="dashboard-card p-6 rounded-xl border border-white/10 flex flex-col md:flex-row md:items-center justify-between gap-4"
            >
              <div className="flex-1 min-w-0">
                <div className="flex flex-wrap items-center gap-2 mb-2">
                  <InstitutionBadge status={user.institutionStatus} />
                  <span className="text-xs text-gray-500 flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    Registered {formatDate(user.createdAt)}
                  </span>
                </div>

                <div className="text-base font-semibold text-white mb-0.5">
                  {user.displayName ?? (
                    <span className="text-gray-400 italic">No display name</span>
                  )}
                </div>
                <div className="text-xs text-gray-400 mb-3">{user.email}</div>

                <div className="flex flex-wrap gap-4 text-xs text-gray-400">
                  {user.college && (
                    <span className="flex items-center gap-1">
                      <Building2 className="w-3.5 h-3.5 text-huddle-purple" />
                      {user.college}
                    </span>
                  )}
                  {user.institutionDomain && (
                    <span className="font-mono bg-white/5 border border-white/10 px-2 py-0.5 rounded text-gray-300">
                      @{user.institutionDomain}
                    </span>
                  )}
                </div>
              </div>

              <div className="flex items-center gap-2 flex-shrink-0 self-end md:self-center">
                <button
                  onClick={() =>
                    setConfirm({
                      userId: user.userId,
                      displayName: user.displayName,
                      action: "verify",
                    })
                  }
                  disabled={!!actionLoading}
                  className="px-4 py-2 rounded-lg bg-green-500/10 hover:bg-green-500/20 text-green-400 border border-green-500/30 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50"
                >
                  <ShieldCheck className="w-3.5 h-3.5" />
                  Verify
                </button>
                <button
                  onClick={() =>
                    setConfirm({
                      userId: user.userId,
                      displayName: user.displayName,
                      action: "reject",
                    })
                  }
                  disabled={!!actionLoading}
                  className="px-4 py-2 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/30 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50"
                >
                  <ShieldX className="w-3.5 h-3.5" />
                  Reject
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

// ─── File Safety Tab ──────────────────────────────────────────────────────────

type FileSafetyAction =
  | { kind: "file-clear"; id: string; name: string }
  | { kind: "file-block"; id: string; name: string }
  | { kind: "file-remove"; id: string; name: string }
  | { kind: "version-clear"; id: string; versionNumber: number; fileName: string }
  | { kind: "version-block"; id: string; versionNumber: number; fileName: string }
  | { kind: "version-remove"; id: string; versionNumber: number; fileName: string };

type FileSafetySubTab = "files" | "versions";

function FileSafetyTab() {
  const [subTab, setSubTab] = useState<FileSafetySubTab>("files");
  const [files, setFiles] = useState<AdminPendingFile[]>([]);
  const [versions, setVersions] = useState<AdminPendingVersion[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionLoading, setActionLoading] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [confirm, setConfirm] = useState<FileSafetyAction | null>(null);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [f, v] = await Promise.all([
        adminFileSafetyService.getPendingFiles(),
        adminFileSafetyService.getPendingVersions(),
      ]);
      setFiles(f || []);
      setVersions(v || []);
    } catch (err: unknown) {
      setError(
        (err instanceof Error ? err.message : null) ||
          "Failed to load file safety queue."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const executeAction = async (notes: string) => {
    if (!confirm) return;
    const id = confirm.id;
    setActionLoading(id);
    setActionError(null);
    try {
      switch (confirm.kind) {
        case "file-clear":
          await adminFileSafetyService.clearFile(id, notes);
          setFiles((prev) => prev.filter((f) => f.id !== id));
          break;
        case "file-block":
          await adminFileSafetyService.blockFile(id, notes);
          setFiles((prev) => prev.filter((f) => f.id !== id));
          break;
        case "file-remove":
          await adminFileSafetyService.removeFile(id, notes);
          setFiles((prev) => prev.filter((f) => f.id !== id));
          break;
        case "version-clear":
          await adminFileSafetyService.clearVersion(id, notes);
          setVersions((prev) => prev.filter((v) => v.id !== id));
          break;
        case "version-block":
          await adminFileSafetyService.blockVersion(id, notes);
          setVersions((prev) => prev.filter((v) => v.id !== id));
          break;
        case "version-remove":
          await adminFileSafetyService.removeVersion(id, notes);
          setVersions((prev) => prev.filter((v) => v.id !== id));
          break;
      }
    } catch (err: unknown) {
      setActionError(
        "Action failed: " + (err instanceof Error ? err.message : "Unknown error")
      );
    } finally {
      setActionLoading(null);
      setConfirm(null);
    }
  };

  const confirmProps = confirm
    ? ((): {
        title: string;
        description: string;
        confirmLabel: string;
        confirmClass: string;
      } => {
        const name =
          confirm.kind.startsWith("version")
            ? `v${(confirm as { versionNumber: number }).versionNumber} of "${(confirm as { fileName: string }).fileName}"`
            : (confirm as { name: string }).name;

        switch (confirm.kind) {
          case "file-clear":
          case "version-clear":
            return {
              title: "Clear File for Download",
              description: `Mark "${name}" as CLEARED. It will become downloadable by workspace members. Only clear files you have personally reviewed.`,
              confirmLabel: "Clear — Allow Downloads",
              confirmClass:
                "bg-green-500/20 hover:bg-green-500/30 text-green-300 border border-green-500/30",
            };
          case "file-block":
          case "version-block":
            return {
              title: "Keep File Blocked",
              description: `Mark "${name}" as BLOCKED_PENDING_REVIEW. It will remain inaccessible to workspace members pending further investigation.`,
              confirmLabel: "Keep Blocked",
              confirmClass:
                "bg-yellow-500/20 hover:bg-yellow-500/30 text-yellow-300 border border-yellow-500/30",
            };
          case "file-remove":
          case "version-remove":
            return {
              title: "Permanently Remove File",
              description: `Permanently delete "${name}" from storage. This action cannot be undone. Workspace members will be notified.`,
              confirmLabel: "Permanently Remove",
              confirmClass:
                "bg-red-500/20 hover:bg-red-500/30 text-red-300 border border-red-500/30",
            };
        }
      })()
    : null;

  return (
    <div>
      {confirm && confirmProps && (
        <ConfirmModal
          title={confirmProps.title}
          description={confirmProps.description}
          confirmLabel={confirmProps.confirmLabel}
          confirmClass={confirmProps.confirmClass}
          notesLabel="Reviewer notes (stored with the record)"
          onConfirm={executeAction}
          onCancel={() => setConfirm(null)}
          loading={!!actionLoading}
        />
      )}

      {/* Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
        <div className="dashboard-card p-5 rounded-xl border border-yellow-500/20 bg-yellow-500/5 flex items-center justify-between">
          <div>
            <div className="text-xs text-yellow-400/80 font-medium uppercase tracking-wider">
              Files Pending
            </div>
            <div className="text-3xl font-bold text-yellow-400 mt-1">
              {files.length}
            </div>
          </div>
          <FileWarning className="w-8 h-8 text-yellow-400/40" />
        </div>
        <div className="dashboard-card p-5 rounded-xl border border-orange-500/20 bg-orange-500/5 flex items-center justify-between">
          <div>
            <div className="text-xs text-orange-400/80 font-medium uppercase tracking-wider">
              Versions Pending
            </div>
            <div className="text-3xl font-bold text-orange-400 mt-1">
              {versions.length}
            </div>
          </div>
          <FileText className="w-8 h-8 text-orange-400/40" />
        </div>
        <div className="dashboard-card p-5 rounded-xl border border-white/10 bg-white/5 flex items-center justify-between">
          <div>
            <div className="text-xs text-gray-400 font-medium uppercase tracking-wider">
              Total Queue
            </div>
            <div className="text-3xl font-bold text-gray-300 mt-1">
              {files.length + versions.length}
            </div>
          </div>
          <button
            onClick={loadAll}
            className="p-2 rounded-lg bg-white/5 hover:bg-white/10 text-gray-300 transition-colors"
            title="Refresh queue"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Important safety notice */}
      <div className="dashboard-card p-4 rounded-xl border border-red-500/20 bg-red-500/5 text-red-300 text-xs mb-6 flex items-start gap-2">
        <AlertTriangle className="w-4 h-4 flex-shrink-0 mt-0.5 text-red-400" />
        <span>
          <strong className="text-white">Fail-closed safety:</strong> Files remain
          inaccessible until an administrator explicitly clears them. Clearing a
          file makes it downloadable by workspace members. Permanently removing
          a file deletes it from storage. Never clear a file without reviewing
          its scan result and scanner notes.
        </span>
      </div>

      {/* Errors */}
      {error && (
        <div className="dashboard-card p-6 rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 text-sm mb-6 flex items-center gap-3">
          <ShieldAlert className="w-6 h-6 flex-shrink-0 text-red-400" />
          <div className="flex-1">
            <div className="font-semibold text-white">Error</div>
            <div className="text-red-300/80 text-xs mt-0.5">{error}</div>
          </div>
          <button
            onClick={loadAll}
            className="px-3 py-1.5 rounded-lg bg-red-500/20 hover:bg-red-500/30 text-white text-xs font-semibold"
          >
            Retry
          </button>
        </div>
      )}
      {actionError && (
        <div className="dashboard-card p-4 rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 text-sm mb-6 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-red-400 flex-shrink-0" />
            <span>{actionError}</span>
          </div>
          <button
            onClick={() => setActionError(null)}
            className="text-gray-400 hover:text-white"
          >
            <XCircle className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Sub-tabs */}
      <div className="flex items-center gap-2 mb-6 border-b border-white/10 pb-4">
        {(["files", "versions"] as const).map((t) => (
          <button
            key={t}
            onClick={() => setSubTab(t)}
            className={`px-4 py-2 rounded-lg text-xs font-semibold transition-colors ${
              subTab === t
                ? "bg-white text-huddle-black"
                : "bg-white/5 text-gray-400 hover:text-white hover:bg-white/10"
            }`}
          >
            {t === "files"
              ? `Pending Files (${files.length})`
              : `Pending Versions (${versions.length})`}
          </button>
        ))}
      </div>

      {/* Content */}
      {loading ? (
        <div className="flex flex-col items-center justify-center py-24 text-gray-400 gap-3">
          <Loader2 className="w-6 h-6 animate-spin text-huddle-coral" />
          <span className="text-sm">Loading safety review queue…</span>
        </div>
      ) : subTab === "files" ? (
        files.length === 0 ? (
          <div className="dashboard-card p-12 rounded-2xl flex flex-col items-center justify-center text-center border border-white/5">
            <CheckCircle className="w-12 h-12 text-gray-500 mb-3" />
            <h3 className="text-lg font-semibold text-white">No files pending</h3>
            <p className="text-gray-400 text-xs mt-1 max-w-sm">
              There are no files awaiting safety assessment.
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {files.map((file) => (
              <div
                key={file.id}
                className="dashboard-card p-6 rounded-xl border border-white/10 flex flex-col gap-4"
              >
                <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <div className="flex flex-wrap items-center gap-2 mb-2">
                      <SafetyBadge state={file.safetyState} />
                      {file.fileType && (
                        <span className="px-2 py-0.5 rounded bg-white/5 border border-white/10 text-gray-300 text-xs font-mono">
                          {file.fileType}
                        </span>
                      )}
                    </div>

                    <div className="text-base font-semibold text-white mb-1 break-all">
                      {file.name}
                    </div>

                    <div className="flex flex-wrap gap-4 text-xs text-gray-400 mb-3">
                      <span>Size: {formatBytes(file.sizeBytes)}</span>
                      <span>Uploaded: {formatDate(file.createdAt)}</span>
                      {file.uploadedBy && (
                        <span>
                          By:{" "}
                          <span className="text-gray-200">
                            {file.uploadedBy.displayName ?? file.uploadedBy.email}
                          </span>
                        </span>
                      )}
                      {file.collaboration?.id && (
                        <Link
                          href={`/collaborations/${file.collaboration.id}/files`}
                          className="text-huddle-purple hover:underline"
                        >
                          View Workspace
                        </Link>
                      )}
                    </div>

                    {file.safetyScanResult && (
                      <div className="text-xs text-gray-400 bg-huddle-dark/60 p-3 rounded-lg border border-white/5 font-mono break-all">
                        <span className="text-gray-500 not-italic font-sans">
                          Scanner result:{" "}
                        </span>
                        {file.safetyScanResult}
                      </div>
                    )}
                  </div>

                  <div className="flex flex-row md:flex-col gap-2 flex-shrink-0 self-end md:self-start">
                    <button
                      onClick={() =>
                        setConfirm({ kind: "file-clear", id: file.id, name: file.name })
                      }
                      disabled={!!actionLoading}
                      className="px-3 py-2 rounded-lg bg-green-500/10 hover:bg-green-500/20 text-green-400 border border-green-500/30 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50 whitespace-nowrap"
                    >
                      <ShieldCheck className="w-3.5 h-3.5" />
                      Clear
                    </button>
                    <button
                      onClick={() =>
                        setConfirm({ kind: "file-block", id: file.id, name: file.name })
                      }
                      disabled={!!actionLoading}
                      className="px-3 py-2 rounded-lg bg-yellow-500/10 hover:bg-yellow-500/20 text-yellow-400 border border-yellow-500/30 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50 whitespace-nowrap"
                    >
                      <ShieldX className="w-3.5 h-3.5" />
                      Keep Blocked
                    </button>
                    <button
                      onClick={() =>
                        setConfirm({ kind: "file-remove", id: file.id, name: file.name })
                      }
                      disabled={!!actionLoading}
                      className="px-3 py-2 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/30 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50 whitespace-nowrap"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                      Delete
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )
      ) : // versions sub-tab
      versions.length === 0 ? (
        <div className="dashboard-card p-12 rounded-2xl flex flex-col items-center justify-center text-center border border-white/5">
          <CheckCircle className="w-12 h-12 text-gray-500 mb-3" />
          <h3 className="text-lg font-semibold text-white">
            No versions pending
          </h3>
          <p className="text-gray-400 text-xs mt-1 max-w-sm">
            There are no file versions awaiting safety assessment.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {versions.map((version) => (
            <div
              key={version.id}
              className="dashboard-card p-6 rounded-xl border border-white/10 flex flex-col gap-4"
            >
              <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex flex-wrap items-center gap-2 mb-2">
                    <SafetyBadge state={version.safetyState} />
                    <span className="px-2 py-0.5 rounded bg-white/5 border border-white/10 text-gray-300 text-xs">
                      v{version.versionNumber}
                    </span>
                  </div>

                  <div className="text-base font-semibold text-white mb-1 break-all">
                    {version.projectFile?.name ?? "Unknown file"}{" "}
                    <span className="text-gray-500 font-normal text-sm">
                      — version {version.versionNumber}
                    </span>
                  </div>

                  <div className="flex flex-wrap gap-4 text-xs text-gray-400 mb-3">
                    <span>Size: {formatBytes(version.sizeBytes)}</span>
                    <span>Created: {formatDate(version.createdAt)}</span>
                    {version.uploadedBy && (
                      <span>
                        By:{" "}
                        <span className="text-gray-200">
                          {version.uploadedBy.displayName ??
                            version.uploadedBy.email}
                        </span>
                      </span>
                    )}
                    {version.projectFile?.collaboration?.id && (
                      <Link
                        href={`/collaborations/${version.projectFile.collaboration.id}/files`}
                        className="text-huddle-purple hover:underline"
                      >
                        View Workspace
                      </Link>
                    )}
                  </div>

                  {version.safetyScanResult && (
                    <div className="text-xs text-gray-400 bg-huddle-dark/60 p-3 rounded-lg border border-white/5 font-mono break-all">
                      <span className="text-gray-500 not-italic font-sans">
                        Scanner result:{" "}
                      </span>
                      {version.safetyScanResult}
                    </div>
                  )}
                </div>

                <div className="flex flex-row md:flex-col gap-2 flex-shrink-0 self-end md:self-start">
                  <button
                    onClick={() =>
                      setConfirm({
                        kind: "version-clear",
                        id: version.id,
                        versionNumber: version.versionNumber,
                        fileName: version.projectFile?.name ?? "file",
                      })
                    }
                    disabled={!!actionLoading}
                    className="px-3 py-2 rounded-lg bg-green-500/10 hover:bg-green-500/20 text-green-400 border border-green-500/30 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50 whitespace-nowrap"
                  >
                    <ShieldCheck className="w-3.5 h-3.5" />
                    Clear
                  </button>
                  <button
                    onClick={() =>
                      setConfirm({
                        kind: "version-block",
                        id: version.id,
                        versionNumber: version.versionNumber,
                        fileName: version.projectFile?.name ?? "file",
                      })
                    }
                    disabled={!!actionLoading}
                    className="px-3 py-2 rounded-lg bg-yellow-500/10 hover:bg-yellow-500/20 text-yellow-400 border border-yellow-500/30 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50 whitespace-nowrap"
                  >
                    <ShieldX className="w-3.5 h-3.5" />
                    Keep Blocked
                  </button>
                  <button
                    onClick={() =>
                      setConfirm({
                        kind: "version-remove",
                        id: version.id,
                        versionNumber: version.versionNumber,
                        fileName: version.projectFile?.name ?? "file",
                      })
                    }
                    disabled={!!actionLoading}
                    className="px-3 py-2 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/30 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50 whitespace-nowrap"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                    Delete
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

// ─── Main Page ────────────────────────────────────────────────────────────────

export default function AdminDashboardPage() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<AdminTab>("reports");

  useEffect(() => {
    if (!isLoggedIn()) {
      router.push("/landing");
    }
  }, [router]);

  const tabs: { id: AdminTab; label: string; icon: React.ReactNode }[] = [
    {
      id: "reports",
      label: "Moderation Reports",
      icon: <ShieldAlert className="w-4 h-4" />,
    },
    {
      id: "institutions",
      label: "Institution Approvals",
      icon: <Building2 className="w-4 h-4" />,
    },
    {
      id: "file-safety",
      label: "File Safety Review",
      icon: <FileWarning className="w-4 h-4" />,
    },
  ];

  return (
    <div className="max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="px-2.5 py-0.5 rounded-full bg-red-500/10 border border-red-500/20 text-red-400 text-xs font-semibold uppercase tracking-wider">
              Admin Area
            </span>
          </div>
          <h1 className="text-3xl md:text-4xl font-display font-bold text-white">
            Administration Dashboard
          </h1>
          <p className="text-gray-400 text-sm mt-1">
            Manage moderation reports, institution approvals, and file safety
            reviews.
          </p>
        </div>
      </div>

      {/* Top-level tab navigation */}
      <div className="flex flex-wrap items-center gap-2 mb-8 border-b border-white/10 pb-4">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`px-4 py-2.5 rounded-lg text-sm font-semibold flex items-center gap-2 transition-colors ${
              activeTab === tab.id
                ? "bg-white text-huddle-black"
                : "bg-white/5 text-gray-400 hover:text-white hover:bg-white/10"
            }`}
          >
            {tab.icon}
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      {activeTab === "reports" && <ModerationTab />}
      {activeTab === "institutions" && <InstitutionTab />}
      {activeTab === "file-safety" && <FileSafetyTab />}
    </div>
  );
}
