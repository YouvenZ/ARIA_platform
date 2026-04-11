"use client";

import { useEffect, useState, useCallback } from "react";
import { AppLayout } from "@/components/shared/layout";
import { Button, Card, CardContent, Badge, Spinner, EmptyState } from "@/components/ui";
import { api } from "@/lib/api";
import { formatDate, timeAgo } from "@/lib/utils";
import {
  CheckCircleIcon,
  RefreshIcon,
  ClockIcon,
  XCircleIcon,
  BanIcon,
  XIcon,
} from "@/components/icons";
import { PipelineResultsPanel } from "@/components/shared/pipeline-results";
import { Pagination } from "@/components/shared/pagination";

const STATUS_COLORS: Record<string, string> = {
  completed: "bg-green-100 text-green-700",
  success: "bg-green-100 text-green-700",
  running: "bg-blue-100 text-blue-700",
  pending: "bg-yellow-100 text-yellow-700",
  queued: "bg-yellow-100 text-yellow-700",
  failed: "bg-red-100 text-red-700",
  cancelled: "bg-gray-100 text-gray-600",
};

const STATUS_ICON_COMPONENTS: Record<string, React.FC<{ size?: number; className?: string }>> = {
  completed: CheckCircleIcon,
  success: CheckCircleIcon,
  running: RefreshIcon,
  pending: ClockIcon,
  queued: ClockIcon,
  failed: XCircleIcon,
  cancelled: BanIcon,
};

const DEMO_EXECUTIONS = [
  {
    id: "exec-001",
    workflow_id: "1",
    workflow_name: "Chest X-Ray AI Pre-Screening",
    status: "completed",
    started_at: new Date(Date.now() - 1000 * 60 * 12).toISOString(),
    completed_at: new Date(Date.now() - 1000 * 60 * 10).toISOString(),
    duration_seconds: 120,
    outputs: {
      pipeline_outputs: { prediction: "Pneumonia", confidence: 0.87, priority: "urgent" },
      node_results: {
        inference: { type: "pytorch_model", predicted_class: "Pneumonia", confidence: 0.87 },
        report: { type: "llm", output: "**RADIOLOGY REPORT**\n\nFinding: Pneumonia (87% confidence)" },
      },
    },
  },
  {
    id: "exec-002",
    workflow_id: "3",
    workflow_name: "Clinical Document Summarizer",
    status: "completed",
    started_at: new Date(Date.now() - 1000 * 60 * 60).toISOString(),
    completed_at: new Date(Date.now() - 1000 * 60 * 58).toISOString(),
    duration_seconds: 45,
    outputs: {
      pipeline_outputs: { llm_output: "Patient presents with acute chest pain..." },
      node_results: {
        summarize: { type: "llm", output: "Patient presents with acute chest pain..." },
      },
    },
  },
];

function formatDuration(seconds: number | null | undefined, startedAt?: string, completedAt?: string): string {
  let secs = seconds;
  if (secs == null && startedAt && completedAt) {
    secs = Math.round((new Date(completedAt).getTime() - new Date(startedAt).getTime()) / 1000);
  }
  if (secs == null || isNaN(secs)) return "\u2014";
  if (secs < 60) return `${secs}s`;
  const min = Math.floor(secs / 60);
  const sec = secs % 60;
  return `${min}m ${sec}s`;
}

export default function ExecutionsPage() {
  const [executions, setExecutions] = useState<any[]>(DEMO_EXECUTIONS);
  const [loading, setLoading] = useState(false);
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [selectedExec, setSelectedExec] = useState<any>(null);
  const [rerunning, setRerunning] = useState(false);
  const [page, setPage] = useState(1);
  const [paginationInfo, setPaginationInfo] = useState({ total: 0, pages: 1, page_size: 20 });

  const loadExecutions = useCallback((pg: number) => {
    setLoading(true);
    Promise.all([api.listExecutions({ page: pg }), api.getMyWorkflows().catch(() => [])])
      .then(([execResp, workflows]) => {
        const execItems = execResp?.items || [];
        if (execItems.length > 0) {
          const wfMap = new Map(workflows.map((w: any) => [w.id, w.name]));
          const enriched = execItems.map((e: any) => ({
            ...e,
            workflow_name: e.workflow_name || wfMap.get(e.workflow_id) || undefined,
          }));
          setExecutions(enriched);
          setPaginationInfo({
            total: execResp.total || 0,
            pages: execResp.pages || 1,
            page_size: execResp.page_size || 20,
          });
        } else {
          setExecutions(DEMO_EXECUTIONS);
          setPaginationInfo({ total: 2, pages: 1, page_size: 20 });
        }
      })
      .catch(() => {
        setExecutions(DEMO_EXECUTIONS);
        setPaginationInfo({ total: 2, pages: 1, page_size: 20 });
      })
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => { loadExecutions(page); }, [page, loadExecutions]);

  const filtered = statusFilter
    ? executions.filter((e) =>
        statusFilter === "completed"
          ? e.status === "completed" || e.status === "success"
          : e.status === statusFilter
      )
    : executions;

  const handleRerun = async () => {
    if (!selectedExec?.workflow_id) return;
    setRerunning(true);
    try {
      const result = await api.executeWorkflow(selectedExec.workflow_id);
      const wfName = selectedExec.workflow_name;
      setExecutions((prev) => [{ ...result, workflow_name: wfName }, ...prev]);
      setSelectedExec({ ...result, workflow_name: wfName });
    } catch {
      // ignore
    } finally {
      setRerunning(false);
    }
  };

  return (
    <AppLayout>
      {/* Header */}
      <div className="mb-8">
        <h1 className="font-heading text-2xl font-bold text-gray-900">
          Execution History
        </h1>
        <p className="text-sm text-gray-500 mt-1">
          Track and review all your workflow executions
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        {[
          { label: "Total Runs", value: paginationInfo.total || executions.length, color: "bg-primary/10 text-primary" },
          { label: "Completed", value: executions.filter((e) => e.status === "completed" || e.status === "success").length, color: "bg-green-50 text-green-600" },
          { label: "Running", value: executions.filter((e) => e.status === "running").length, color: "bg-blue-50 text-blue-600" },
          { label: "Failed", value: executions.filter((e) => e.status === "failed").length, color: "bg-red-50 text-red-600" },
        ].map((stat) => (
          <Card key={stat.label}>
            <CardContent className="p-4 flex items-center gap-3">
              <div className={`h-10 w-10 rounded-lg ${stat.color} flex items-center justify-center text-lg font-bold`}>
                {stat.value}
              </div>
              <span className="text-sm text-gray-600">{stat.label}</span>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Filters */}
      <div className="flex gap-2 mb-4">
        {["", "completed", "running", "pending", "failed"].map((s) => (
          <button
            key={s}
            onClick={() => setStatusFilter(s)}
            className={`rounded-full px-3 py-1 text-xs font-medium transition-colors ${
              statusFilter === s
                ? "bg-primary text-white"
                : "bg-gray-100 text-gray-600 hover:bg-gray-200"
            }`}
          >
            {s || "All"}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner className="h-8 w-8" />
        </div>
      ) : filtered.length === 0 ? (
        <EmptyState
          title="No executions found"
          description="Run a workflow to see execution history here"
        />
      ) : (
        <div className="flex gap-6">
          {/* Table */}
          <div className="flex-1">
            <Card>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-gray-100">
                      <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Workflow</th>
                      <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Status</th>
                      <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Started</th>
                      <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Duration</th>
                      <th className="px-4 py-3"></th>
                    </tr>
                  </thead>
                  <tbody>
                    {filtered.map((exec) => (
                      <tr
                        key={exec.id}
                        onClick={() => setSelectedExec(exec)}
                        className={`border-b border-gray-50 cursor-pointer hover:bg-gray-50 transition-colors ${
                          selectedExec?.id === exec.id ? "bg-primary/5" : ""
                        }`}
                      >
                        <td className="px-4 py-3">
                          <span className="font-medium text-gray-900">
                            {exec.workflow_name || `Workflow ${exec.workflow_id}`}
                          </span>
                          <span className="block text-xs text-gray-400 font-mono">{exec.id}</span>
                        </td>
                        <td className="px-4 py-3">
                          <span className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ${STATUS_COLORS[exec.status] || "bg-gray-100 text-gray-600"}`}>
                            {(() => { const IC = STATUS_ICON_COMPONENTS[exec.status]; return IC ? <IC size={13} /> : null; })()}
                            {exec.status}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-gray-500">
                          {exec.started_at ? timeAgo(exec.started_at) : "\u2014"}
                        </td>
                        <td className="px-4 py-3 text-gray-500 font-mono text-xs">
                          {formatDuration(exec.duration_seconds, exec.started_at, exec.completed_at)}
                        </td>
                        <td className="px-4 py-3 text-right">
                          <button className="text-xs text-primary hover:underline">View</button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>

            <Pagination
              page={page}
              pages={paginationInfo.pages}
              total={paginationInfo.total}
              onPageChange={setPage}
            />
          </div>

          {/* Detail Panel */}
          {selectedExec && (
            <div className="w-96 shrink-0">
              <Card>
                <CardContent className="p-5">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="font-heading font-semibold text-gray-900">Execution Detail</h3>
                    <button onClick={() => setSelectedExec(null)} className="text-gray-400 hover:text-gray-600">
                      <XIcon size={16} />
                    </button>
                  </div>

                  <div className="space-y-3 text-sm">
                    <div>
                      <span className="text-xs text-gray-400 uppercase block mb-0.5">Workflow</span>
                      <span className="text-gray-900 font-medium">
                        {selectedExec.workflow_name || `Workflow ${selectedExec.workflow_id}`}
                      </span>
                    </div>
                    <div>
                      <span className="text-xs text-gray-400 uppercase block mb-0.5">Status</span>
                      <span className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ${STATUS_COLORS[selectedExec.status]}`}>
                        {(() => { const IC = STATUS_ICON_COMPONENTS[selectedExec.status]; return IC ? <IC size={13} /> : null; })()}{" "}
                        {selectedExec.status}
                      </span>
                    </div>
                    <div>
                      <span className="text-xs text-gray-400 uppercase block mb-0.5">Started</span>
                      <span className="text-gray-700">{selectedExec.started_at ? formatDate(selectedExec.started_at) : "\u2014"}</span>
                    </div>
                    <div>
                      <span className="text-xs text-gray-400 uppercase block mb-0.5">Duration</span>
                      <span className="text-gray-700 font-mono">
                        {formatDuration(null, selectedExec.started_at, selectedExec.completed_at)}
                      </span>
                    </div>

                    {selectedExec.error && (
                      <div>
                        <span className="text-xs text-gray-400 uppercase block mb-0.5">Error</span>
                        <div className="rounded-md bg-red-50 p-2 text-xs text-red-600 font-mono">{selectedExec.error}</div>
                      </div>
                    )}
                  </div>

                  <PipelineResultsPanel outputs={selectedExec.outputs} />

                  <div className="mt-4 pt-4 border-t border-gray-100">
                    <Button size="sm" variant="outline" className="w-full" onClick={handleRerun} disabled={rerunning}>
                      {rerunning ? "Running..." : "Re-run Workflow"}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </div>
      )}
    </AppLayout>
  );
}
