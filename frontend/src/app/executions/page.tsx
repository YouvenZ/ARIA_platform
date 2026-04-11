"use client";

import { useEffect, useState } from "react";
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

const NODE_TYPE_COLORS: Record<string, string> = {
  pytorch_model: "#6366f1",
  sklearn_model: "#8b5cf6",
  llm: "#0d9488",
  captum: "#f59e0b",
  rule_engine: "#ef4444",
  dicom_op: "#3b82f6",
  hl7_fhir: "#10b981",
  python: "#64748b",
  notification: "#f97316",
  data_transform: "#06b6d4",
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
  if (secs == null || isNaN(secs)) return "—";
  if (secs < 60) return `${secs}s`;
  const min = Math.floor(secs / 60);
  const sec = secs % 60;
  return `${min}m ${sec}s`;
}

// â”€â”€ Pipeline Results Panel â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

function NodeResultCard({ nodeId, result }: { nodeId: string; result: any }) {
  const type = result?.type || "unknown";
  const color = NODE_TYPE_COLORS[type] || "#94a3b8";

  if (type === "llm") {
    return (
      <div className="rounded-lg border border-teal-200 bg-teal-50/50 p-3">
        <div className="flex items-center gap-2 mb-2">
          <span
            className="rounded px-2 py-0.5 text-white text-xs font-medium"
            style={{ backgroundColor: color }}
          >
            LLM
          </span>
          <span className="text-xs text-gray-500 font-mono">{nodeId}</span>
          {result.model && (
            <span className="text-xs text-gray-400">· {result.model}</span>
          )}
          {result.provider && (
            <span className="rounded bg-teal-100 text-teal-700 px-1.5 py-0.5 text-[10px] font-medium ml-auto">{result.provider}</span>
          )}
        </div>
        <div className="bg-white rounded border border-teal-100 p-3 text-xs text-gray-700 whitespace-pre-wrap max-h-48 overflow-y-auto font-mono leading-relaxed">
          {result.output || "No output"}
        </div>
        {(result.input_tokens || result.output_tokens) ? (
          <p className="text-xs text-gray-400 mt-1">
            {result.input_tokens} in · {result.output_tokens} out tokens
          </p>
        ) : null}
        {result.note && (
          <p className="text-xs text-amber-600 mt-1 italic">{result.note}</p>
        )}
      </div>
    );
  }

  if (type === "pytorch_model" || type === "sklearn_model") {
    const probs = result.probabilities || {};
    const sorted = Object.entries(probs).sort(([, a]: any, [, b]: any) => b - a);
    return (
      <div className="rounded-lg border border-indigo-200 bg-indigo-50/40 p-3">
        <div className="flex items-center gap-2 mb-2">
          <span
            className="rounded px-2 py-0.5 text-white text-xs font-medium"
            style={{ backgroundColor: color }}
          >
            {type === "pytorch_model" ? "PyTorch" : "sklearn"}
          </span>
          <span className="text-xs text-gray-500 font-mono">{nodeId}</span>
          <span className="text-xs text-gray-400">· {result.model || result.model_type}</span>
        </div>
        <div className="flex items-center gap-2 mb-2">
          <span className="text-sm font-semibold text-indigo-700">
            {result.predicted_class}
          </span>
          <span className="text-xs bg-indigo-100 text-indigo-600 rounded-full px-2 py-0.5">
            {((result.confidence || 0) * 100).toFixed(1)}%
          </span>
        </div>
        {sorted.slice(0, 4).map(([cls, prob]: any) => (
          <div key={cls} className="flex items-center gap-2 mb-1">
            <span className="text-xs text-gray-500 w-32 truncate">{cls}</span>
            <div className="flex-1 h-1.5 bg-gray-200 rounded-full overflow-hidden">
              <div
                className="h-full rounded-full bg-indigo-500"
                style={{ width: `${prob * 100}%` }}
              />
            </div>
            <span className="text-xs text-gray-400 w-10 text-right">
              {(prob * 100).toFixed(1)}%
            </span>
          </div>
        ))}
        {result.inference_time_ms && (
          <p className="text-xs text-gray-400 mt-1">{result.inference_time_ms} ms · {result.weights_status}</p>
        )}
      </div>
    );
  }

  if (type === "captum") {
    const attrMap = result.attribution_map;
    const attrs = result.attributions;
    return (
      <div className="rounded-lg border border-amber-200 bg-amber-50/40 p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="rounded px-2 py-0.5 text-white text-xs font-medium" style={{ backgroundColor: color }}>
            XAI
          </span>
          <span className="text-xs text-gray-500 font-mono">{nodeId}</span>
          <span className="text-xs text-gray-400">· {result.method}</span>
        </div>
        {attrMap && (
          <div className="text-xs text-gray-700 space-y-1">
            <p><span className="text-gray-500">Region:</span> {attrMap.peak_region}</p>
            <p><span className="text-gray-500">Peak activation:</span> {attrMap.peak_value}</p>
            <p className="text-gray-500 italic">{result.interpretation}</p>
          </div>
        )}
        {attrs && (
          <div className="text-xs text-gray-700 space-y-1">
            {Object.entries(attrs).slice(0, 4).map(([k, v]: any) => (
              <div key={k} className="flex items-center gap-2">
                <span className="text-gray-500 w-16">{k}</span>
                <div className="flex-1 h-1.5 bg-gray-200 rounded-full overflow-hidden">
                  <div
                    className="h-full rounded-full"
                    style={{
                      width: `${Math.abs(v) * 100}%`,
                      backgroundColor: v >= 0 ? "#f59e0b" : "#ef4444",
                    }}
                  />
                </div>
                <span className="text-xs text-gray-400 w-12 text-right">{v.toFixed(3)}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  }

  if (type === "rule_engine") {
    const priorityColors: Record<string, string> = {
      urgent: "bg-red-100 text-red-700",
      review: "bg-amber-100 text-amber-700",
      normal: "bg-green-100 text-green-700",
    };
    return (
      <div className="rounded-lg border border-red-200 bg-red-50/30 p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="rounded px-2 py-0.5 text-white text-xs font-medium" style={{ backgroundColor: color }}>
            Rules
          </span>
          <span className="text-xs text-gray-500 font-mono">{nodeId}</span>
        </div>
        <div className="flex items-center gap-2 mb-2">
          <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${priorityColors[result.priority_level] || "bg-gray-100 text-gray-600"}`}>
            Priority: {result.priority_level}
          </span>
          <span className="text-xs text-gray-400">{result.rules_evaluated} rules evaluated</span>
        </div>
        {result.fired_rules?.length > 0 && (
          <div className="text-xs text-gray-600">
            <p className="text-gray-400 mb-1">Fired:</p>
            {result.fired_rules.map((r: string, i: number) => (
              <p key={i} className="font-mono">{r} → {result.flags?.[i]}</p>
            ))}
          </div>
        )}
      </div>
    );
  }

  // Generic node
  return (
    <div className="rounded-lg border border-gray-200 bg-gray-50 p-3">
      <div className="flex items-center gap-2 mb-1">
        <span
          className="rounded px-2 py-0.5 text-white text-xs font-medium"
          style={{ backgroundColor: color }}
        >
          {type}
        </span>
        <span className="text-xs text-gray-500 font-mono">{nodeId}</span>
      </div>
      <div className="text-xs text-gray-600 space-y-0.5">
        {Object.entries(result)
          .filter(([k]) => !["node_id", "type", "status"].includes(k))
          .slice(0, 4)
          .map(([k, v]) => (
            <p key={k}>
              <span className="text-gray-400">{k}:</span>{" "}
              {typeof v === "object" ? JSON.stringify(v) : String(v)}
            </p>
          ))}
      </div>
    </div>
  );
}

function PipelineResultsPanel({ outputs }: { outputs: any }) {
  if (!outputs) return null;

  const nodeResults = outputs.node_results || {};
  const pipelineOutputs = outputs.pipeline_outputs || {};
  const metadata = outputs.pipeline_metadata;
  const hasNodes = Object.keys(nodeResults).length > 0;

  if (!hasNodes && !pipelineOutputs.llm_output && !pipelineOutputs.prediction) return null;

  return (
    <div className="mt-4 pt-4 border-t border-gray-100">
      <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-3">
        Pipeline Results
      </h4>

      {/* Summary bar */}
      {(pipelineOutputs.prediction || pipelineOutputs.priority || metadata) && (
        <div className="flex flex-wrap gap-2 mb-3">
          {pipelineOutputs.prediction && (
            <span className="rounded-full bg-indigo-100 text-indigo-700 px-2 py-0.5 text-xs font-medium">
              {pipelineOutputs.prediction}
              {pipelineOutputs.confidence != null &&
                ` · ${(pipelineOutputs.confidence * 100).toFixed(1)}%`}
            </span>
          )}
          {pipelineOutputs.priority && pipelineOutputs.priority !== "normal" && (
            <span
              className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                pipelineOutputs.priority === "urgent"
                  ? "bg-red-100 text-red-700"
                  : "bg-amber-100 text-amber-700"
              }`}
            >
              {pipelineOutputs.priority}
            </span>
          )}
          {metadata && (
            <span className="rounded-full bg-gray-100 text-gray-500 px-2 py-0.5 text-xs">
              {metadata.nodes_completed}/{metadata.total_nodes} nodes · {metadata.total_time_ms}ms
            </span>
          )}
        </div>
      )}

      {/* Node result cards */}
      <div className="space-y-2 max-h-96 overflow-y-auto pr-1">
        {Object.entries(nodeResults).map(([nodeId, result]) => (
          <NodeResultCard key={nodeId} nodeId={nodeId} result={result} />
        ))}
      </div>
    </div>
  );
}

export default function ExecutionsPage() {
  const [executions, setExecutions] = useState<any[]>(DEMO_EXECUTIONS);
  const [loading, setLoading] = useState(false);
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [selectedExec, setSelectedExec] = useState<any>(null);
  const [rerunning, setRerunning] = useState(false);

  useEffect(() => {
    setLoading(true);
    Promise.all([api.listExecutions(), api.getMyWorkflows().catch(() => [])])
      .then(([execData, workflows]) => {
        if (execData && execData.length > 0) {
          const wfMap = new Map(workflows.map((w: any) => [w.id, w.name]));
          const enriched = execData.map((e: any) => ({
            ...e,
            workflow_name: e.workflow_name || wfMap.get(e.workflow_id) || undefined,
          }));
          setExecutions(enriched);
        } else {
          setExecutions(DEMO_EXECUTIONS);
        }
      })
      .catch(() => setExecutions(DEMO_EXECUTIONS))
      .finally(() => setLoading(false));
  }, []);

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
          { label: "Total Runs", value: executions.length, color: "bg-primary/10 text-primary" },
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
                      <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">
                        Workflow
                      </th>
                      <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">
                        Status
                      </th>
                      <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">
                        Started
                      </th>
                      <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">
                        Duration
                      </th>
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
                          <span className="block text-xs text-gray-400 font-mono">
                            {exec.id}
                          </span>
                        </td>
                        <td className="px-4 py-3">
                          <span
                            className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ${
                              STATUS_COLORS[exec.status] || "bg-gray-100 text-gray-600"
                            }`}
                          >
                            {(() => { const IC = STATUS_ICON_COMPONENTS[exec.status]; return IC ? <IC size={13} /> : null; })()}
                            {exec.status}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-gray-500">
                        {exec.started_at ? timeAgo(exec.started_at) : "—"}
                        </td>
                        <td className="px-4 py-3 text-gray-500 font-mono text-xs">
                          {formatDuration(exec.duration_seconds, exec.started_at, exec.completed_at)}
                        </td>
                        <td className="px-4 py-3 text-right">
                          <button className="text-xs text-primary hover:underline">
                            View
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </div>

          {/* Detail Panel */}
          {selectedExec && (
            <div className="w-96 shrink-0">
              <Card>
                <CardContent className="p-5">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="font-heading font-semibold text-gray-900">
                      Execution Detail
                    </h3>
                    <button
                      onClick={() => setSelectedExec(null)}
                      className="text-gray-400 hover:text-gray-600"
                    >
                      <XIcon size={16} />
                    </button>
                  </div>

                  <div className="space-y-3 text-sm">
                    <div>
                      <span className="text-xs text-gray-400 uppercase block mb-0.5">
                        Workflow
                      </span>
                      <span className="text-gray-900 font-medium">
                        {selectedExec.workflow_name ||
                          `Workflow ${selectedExec.workflow_id}`}
                      </span>
                    </div>
                    <div>
                      <span className="text-xs text-gray-400 uppercase block mb-0.5">
                        Status
                      </span>
                      <span
                        className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ${
                          STATUS_COLORS[selectedExec.status]
                        }`}
                      >
                        {(() => { const IC = STATUS_ICON_COMPONENTS[selectedExec.status]; return IC ? <IC size={13} /> : null; })()}{" "}
                        {selectedExec.status}
                      </span>
                    </div>
                    <div>
                      <span className="text-xs text-gray-400 uppercase block mb-0.5">
                        Started
                      </span>
                      <span className="text-gray-700">
                        {selectedExec.started_at
                          ? formatDate(selectedExec.started_at)
                          : "—"}
                      </span>
                    </div>
                    <div>
                      <span className="text-xs text-gray-400 uppercase block mb-0.5">
                        Duration
                      </span>
                      <span className="text-gray-700 font-mono">
                        {formatDuration(
                          null,
                          selectedExec.started_at,
                          selectedExec.completed_at,
                        )}
                      </span>
                    </div>

                    {selectedExec.error && (
                      <div>
                        <span className="text-xs text-gray-400 uppercase block mb-0.5">Error</span>
                        <div className="rounded-md bg-red-50 p-2 text-xs text-red-600 font-mono">
                          {selectedExec.error}
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Pipeline results */}
                  <PipelineResultsPanel outputs={selectedExec.outputs} />

                  <div className="mt-4 pt-4 border-t border-gray-100">
                    <Button
                      size="sm"
                      variant="outline"
                      className="w-full"
                      onClick={handleRerun}
                      disabled={rerunning}
                    >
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

