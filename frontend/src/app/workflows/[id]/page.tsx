"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { AppLayout } from "@/components/shared/layout";
import { Button, Card, CardContent, Badge, Spinner } from "@/components/ui";
import { useToast } from "@/components/shared/toast-provider";
import { useAuthStore } from "@/stores/auth";
import { api } from "@/lib/api";
import { formatDate, timeAgo, NODE_TYPE_COLORS } from "@/lib/utils";
import {
  SpecialtyIcon,
  StarIcon,
  StarFilledIcon,
  ForkIcon,
  ExecutionIcon,
  PublishIcon,
} from "@/components/icons";

// ── Inline pipeline result rendering (mirrors executions page) ─────────────

const RESULT_NODE_COLORS: Record<string, string> = {
  pytorch_model: "#6366f1",
  sklearn_model: "#8b5cf6",
  llm: "#0d9488",
  captum: "#f59e0b",
  rule_engine: "#ef4444",
  dicom_op: "#3b82f6",
  hl7_fhir: "#10b981",
  python: "#64748b",
  notification: "#f97316",
};

function NodeResultCard({ nodeId, result }: { nodeId: string; result: any }) {
  const type = result?.type || "unknown";
  const color = RESULT_NODE_COLORS[type] || "#94a3b8";

  if (type === "llm") {
    return (
      <div className="rounded-lg border border-teal-200 bg-teal-50/50 p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="rounded px-2 py-0.5 text-white text-xs font-medium" style={{ backgroundColor: color }}>LLM</span>
          <span className="text-xs text-gray-500 font-mono">{nodeId}</span>
          {result.model && <span className="text-xs text-gray-400">· {result.model}</span>}
          {result.provider && (
            <span className="rounded bg-teal-100 text-teal-700 px-1.5 py-0.5 text-[10px] font-medium ml-auto">{result.provider}</span>
          )}
        </div>
        <div className="bg-white rounded border border-teal-100 p-3 text-xs text-gray-700 whitespace-pre-wrap max-h-52 overflow-y-auto font-mono leading-relaxed">
          {result.output || "No output"}
        </div>
        {result.note && <p className="text-xs text-amber-600 mt-1 italic">{result.note}</p>}
        {(result.input_tokens || result.output_tokens) ? (
          <p className="text-xs text-gray-400 mt-1">{result.input_tokens} in · {result.output_tokens} out tokens</p>
        ) : null}
      </div>
    );
  }

  if (type === "pytorch_model" || type === "sklearn_model") {
    const probs = result.probabilities || {};
    const sorted = Object.entries(probs).sort(([, a]: any, [, b]: any) => b - a);
    return (
      <div className="rounded-lg border border-indigo-200 bg-indigo-50/40 p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="rounded px-2 py-0.5 text-white text-xs font-medium" style={{ backgroundColor: color }}>
            {type === "pytorch_model" ? "PyTorch" : "sklearn"}
          </span>
          <span className="text-xs text-gray-500 font-mono">{nodeId}</span>
          <span className="text-xs text-gray-400">· {result.model || result.model_type}</span>
        </div>
        <div className="flex items-center gap-2 mb-2">
          <span className="text-sm font-semibold text-indigo-700">{result.predicted_class}</span>
          <span className="text-xs bg-indigo-100 text-indigo-600 rounded-full px-2 py-0.5">
            {((result.confidence || 0) * 100).toFixed(1)}%
          </span>
        </div>
        {sorted.slice(0, 4).map(([cls, prob]: any) => (
          <div key={cls} className="flex items-center gap-2 mb-1">
            <span className="text-xs text-gray-500 w-36 truncate">{cls}</span>
            <div className="flex-1 h-1.5 bg-gray-200 rounded-full overflow-hidden">
              <div className="h-full rounded-full bg-indigo-500" style={{ width: `${prob * 100}%` }} />
            </div>
            <span className="text-xs text-gray-400 w-10 text-right">{(prob * 100).toFixed(1)}%</span>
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
          <span className="rounded px-2 py-0.5 text-white text-xs font-medium" style={{ backgroundColor: color }}>XAI</span>
          <span className="text-xs text-gray-500 font-mono">{nodeId}</span>
          <span className="text-xs text-gray-400">· {result.method}</span>
        </div>
        {attrMap && (
          <div className="text-xs text-gray-700 space-y-0.5">
            <p><span className="text-gray-500">Region:</span> {attrMap.peak_region}</p>
            <p><span className="text-gray-500">Peak:</span> {attrMap.peak_value}</p>
            {result.interpretation && <p className="text-gray-500 italic">{result.interpretation}</p>}
          </div>
        )}
        {attrs && (
          <div className="text-xs space-y-1">
            {Object.entries(attrs).slice(0, 4).map(([k, v]: any) => (
              <div key={k} className="flex items-center gap-2">
                <span className="text-gray-500 w-16">{k}</span>
                <div className="flex-1 h-1.5 bg-gray-200 rounded-full overflow-hidden">
                  <div className="h-full rounded-full" style={{ width: `${Math.abs(v) * 100}%`, backgroundColor: v >= 0 ? "#f59e0b" : "#ef4444" }} />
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
    const pcls: Record<string, string> = { urgent: "bg-red-100 text-red-700", review: "bg-amber-100 text-amber-700", normal: "bg-green-100 text-green-700" };
    return (
      <div className="rounded-lg border border-red-200 bg-red-50/30 p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="rounded px-2 py-0.5 text-white text-xs font-medium" style={{ backgroundColor: color }}>Rules</span>
          <span className="text-xs text-gray-500 font-mono">{nodeId}</span>
        </div>
        <div className="flex items-center gap-2">
          <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${pcls[result.priority_level] || "bg-gray-100"}`}>
            Priority: {result.priority_level}
          </span>
          <span className="text-xs text-gray-400">{result.rules_evaluated} rules</span>
        </div>
        {result.fired_rules?.length > 0 && (
          <div className="mt-1 text-xs text-gray-600">
            {result.fired_rules.map((r: string, i: number) => (
              <p key={i} className="font-mono">{r} → {result.flags?.[i]}</p>
            ))}
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="rounded-lg border border-gray-200 bg-gray-50 p-3">
      <div className="flex items-center gap-2 mb-1">
        <span className="rounded px-2 py-0.5 text-white text-xs font-medium" style={{ backgroundColor: color }}>{type}</span>
        <span className="text-xs text-gray-500 font-mono">{nodeId}</span>
      </div>
      <div className="text-xs text-gray-600 space-y-0.5">
        {Object.entries(result).filter(([k]) => !["node_id","type","status"].includes(k)).slice(0,4).map(([k, v]) => (
          <p key={k}><span className="text-gray-400">{k}:</span> {typeof v === "object" ? JSON.stringify(v) : String(v)}</p>
        ))}
      </div>
    </div>
  );
}

function ExecutionResultBanner({ result }: { result: any }) {
  if (!result) return null;
  const nodeResults = result.outputs?.node_results || {};
  const pipelineOutputs = result.outputs?.pipeline_outputs || {};
  const metadata = result.outputs?.pipeline_metadata;
  const hasNodes = Object.keys(nodeResults).length > 0;

  return (
    <Card className="mb-6 border-green-200 bg-green-50/60">
      <CardContent className="p-4">
        {/* Header */}
        <div className="flex items-center gap-3 mb-3">
          <Badge variant="success">Pipeline Complete</Badge>
          <span className="text-sm text-gray-600">Status: {result.status}</span>
          {metadata && (
            <span className="text-xs text-gray-400 ml-auto">
              {metadata.nodes_completed}/{metadata.total_nodes} nodes · {metadata.total_time_ms} ms
            </span>
          )}
        </div>

        {/* Summary pills */}
        <div className="flex flex-wrap gap-2 mb-3">
          {pipelineOutputs.prediction && (
            <span className="rounded-full bg-indigo-100 text-indigo-700 px-2.5 py-0.5 text-xs font-medium">
              {pipelineOutputs.prediction}
              {pipelineOutputs.confidence != null && ` · ${(pipelineOutputs.confidence * 100).toFixed(1)}%`}
            </span>
          )}
          {pipelineOutputs.priority && pipelineOutputs.priority !== "normal" && (
            <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${pipelineOutputs.priority === "urgent" ? "bg-red-100 text-red-700" : "bg-amber-100 text-amber-700"}`}>
              {pipelineOutputs.priority}
            </span>
          )}
        </div>

        {/* Node result cards */}
        {hasNodes && (
          <div className="space-y-2 max-h-[480px] overflow-y-auto">
            {Object.entries(nodeResults).map(([nid, res]) => (
              <NodeResultCard key={nid} nodeId={nid} result={res} />
            ))}
          </div>
        )}

        {/* Raw fallback */}
        {!hasNodes && (
          <pre className="text-xs font-mono bg-white rounded p-3 border border-green-200 overflow-auto max-h-48">
            {JSON.stringify(result.outputs || result, null, 2)}
          </pre>
        )}
      </CardContent>
    </Card>
  );
}

// ─────────────────────────────────────────────────────────────────────────────

export default function WorkflowDetailPage() {
  const { id } = useParams();
  const router = useRouter();
  const { user } = useAuthStore();
  const { toast } = useToast();
  const [workflow, setWorkflow] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [executing, setExecuting] = useState(false);
  const [executionResult, setExecutionResult] = useState<any>(null);
  const [activeTab, setActiveTab] = useState("overview");
  const [executions, setExecutions] = useState<any[]>([]);
  const [loadingExecs, setLoadingExecs] = useState(false);
  const [starred, setStarred] = useState(false);
  const [starCount, setStarCount] = useState(0);
  const [reviews, setReviews] = useState<any[]>([]);
  const [reviewText, setReviewText] = useState("");
  const [reviewRating, setReviewRating] = useState(5);
  const [submittingReview, setSubmittingReview] = useState(false);

  useEffect(() => {
    api
      .getWorkflow(id as string)
      .then((wf) => {
        setWorkflow(wf);
        setStarCount(wf.star_count || 0);
      })
      .catch(() => router.push("/workflows"))
      .finally(() => setLoading(false));

    // Check if user has starred this workflow
    api.checkStar(id as string).then((res) => setStarred(res.starred)).catch(() => {});
  }, [id, router]);

  // Load executions when the tab is active or after a new execution
  useEffect(() => {
    if (activeTab === "executions" || executionResult) {
      setLoadingExecs(true);
      api
        .listExecutions({ workflow_id: id as string })
        .then(setExecutions)
        .catch(() => {})
        .finally(() => setLoadingExecs(false));
    }
  }, [id, activeTab, executionResult]);

  // Load reviews when reviews tab is active
  useEffect(() => {
    if (activeTab === "reviews") {
      api.getReviews(id as string).then(setReviews).catch(() => {});
    }
  }, [id, activeTab]);

  const handleExecute = async () => {
    setExecuting(true);
    try {
      const result = await api.executeWorkflow(workflow.id);
      setExecutionResult(result);
      toast({ title: "Workflow executed successfully", variant: "success" });
    } catch {
      toast({ title: "Execution failed", description: "Is the backend running?", variant: "error" });
    } finally {
      setExecuting(false);
    }
  };

  const handleFork = async () => {
    try {
      const forked = await api.forkWorkflow(workflow.id);
      toast({ title: "Workflow forked!", variant: "success" });
      router.push(`/workflows/${forked.id}`);
    } catch {
      toast({ title: "Fork failed", variant: "error" });
    }
  };

  const handleStar = async () => {
    try {
      if (starred) {
        const res = await api.unstarWorkflow(workflow.id);
        setStarred(false);
        setStarCount(res.star_count);
      } else {
        const res = await api.starWorkflow(workflow.id);
        setStarred(true);
        setStarCount(res.star_count);
      }
    } catch {
      toast({ title: "Failed to update star", variant: "error" });
    }
  };

  const isOwner = user && workflow && user.id === String(workflow.author_id);

  const handlePublishToggle = async () => {
    try {
      if (workflow.status === "published") {
        const updated = await api.unpublishWorkflow(workflow.id);
        setWorkflow(updated);
        toast({ title: "Workflow unpublished", variant: "info" });
      } else {
        const updated = await api.publishWorkflow(workflow.id);
        setWorkflow(updated);
        toast({ title: "Workflow published!", variant: "success" });
      }
    } catch {
      toast({ title: "Failed to update status", variant: "error" });
    }
  };

  const handleSubmitReview = async () => {
    setSubmittingReview(true);
    try {
      const review = await api.createReview(workflow.id, {
        rating: reviewRating,
        text: reviewText || undefined,
      });
      setReviews((prev) => [review, ...prev]);
      setReviewText("");
      setReviewRating(5);
      toast({ title: "Review submitted!", variant: "success" });
    } catch {
      toast({ title: "Failed to submit review", description: "You may have already reviewed this workflow.", variant: "error" });
    } finally {
      setSubmittingReview(false);
    }
  };

  if (loading) {
    return (
      <AppLayout>
        <div className="flex justify-center py-12">
          <Spinner className="h-8 w-8" />
        </div>
      </AppLayout>
    );
  }

  if (!workflow) return null;

  return (
    <AppLayout>
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <SpecialtyIcon specialty={workflow.category} size={24} className="text-primary" />
              <h1 className="font-heading text-2xl font-bold text-gray-900">
                {workflow.name}
              </h1>
              <Badge
                variant={workflow.status === "published" ? "success" : "warning"}
              >
                {workflow.status}
              </Badge>
            </div>
            <p className="text-gray-600 max-w-2xl">{workflow.description}</p>
            <div className="flex items-center gap-4 mt-3 text-sm text-gray-500">
              <span>v{workflow.version}</span>
              <span>·</span>
              <span className="flex items-center gap-1"><StarFilledIcon size={14} className="text-amber-400" /> {starCount}</span>
              <span>·</span>
              <span className="flex items-center gap-1"><ForkIcon size={14} /> {workflow.fork_count} forks</span>
              <span>·</span>
              <span className="flex items-center gap-1"><ExecutionIcon size={14} /> {workflow.execution_count} runs</span>
              <span>·</span>
              <span>Updated {formatDate(workflow.updated_at)}</span>
            </div>
          </div>
          <div className="flex gap-2">
            <Button
              variant={starred ? "accent" : "outline"}
              size="sm"
              onClick={handleStar}
            >
              {starred ? <><StarFilledIcon size={14} className="inline" /> Starred</> : <><StarIcon size={14} className="inline" /> Star</>}
            </Button>
            {isOwner && (
              <Button
                variant={workflow.status === "published" ? "ghost" : "accent"}
                size="sm"
                onClick={handlePublishToggle}
              >
                {workflow.status === "published" ? "Unpublish" : <><PublishIcon size={14} className="inline" /> Publish</>}
              </Button>
            )}
            <Button variant="outline" size="sm" onClick={handleFork}>
              <ForkIcon size={14} className="inline mr-1" /> Fork
            </Button>
            <Button size="sm" onClick={handleExecute} disabled={executing}>
              {executing ? "Running..." : <><ExecutionIcon size={14} className="inline mr-1" /> Run Workflow</>}
            </Button>
          </div>
        </div>
      </div>

      {/* Tags */}
      {workflow.tags && workflow.tags.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-6">
          {workflow.tags.map((tag: string) => (
            <span
              key={tag}
              className="rounded-full bg-gray-100 px-3 py-1 text-xs text-gray-600"
            >
              {tag}
            </span>
          ))}
        </div>
      )}

      {/* Execution Result */}
      {executionResult && (
        <ExecutionResultBanner result={executionResult} />
      )}

      {/* Tabs */}
      <div className="border-b border-gray-200 mb-6">
        <div className="flex gap-6">
          {["overview", "definition", "executions", "reviews"].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`pb-3 text-sm font-medium capitalize transition-colors ${
                activeTab === tab
                  ? "border-b-2 border-primary text-primary"
                  : "text-gray-500 hover:text-gray-700"
              }`}
            >
              {tab}
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content */}
      {activeTab === "overview" && (
        <div className="grid grid-cols-3 gap-6">
          <div className="col-span-2">
            <Card>
              <CardContent className="p-6">
                <h3 className="font-heading font-semibold text-gray-900 mb-4">
                  Workflow Pipeline
                </h3>
                {workflow.definition ? (
                  <div className="space-y-3">
                    {workflow.definition.nodes?.map((node: any, i: number) => (
                      <div
                        key={i}
                        className="flex items-center gap-3 rounded-lg border border-gray-200 p-3"
                      >
                        <div
                          className="h-8 w-8 rounded-lg flex items-center justify-center text-white text-xs font-bold"
                          style={{
                            backgroundColor:
                              NODE_TYPE_COLORS[node.type] || "#94a3b8",
                          }}
                        >
                          {i + 1}
                        </div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">
                            {node.label || node.id}
                          </p>
                          <p className="text-xs text-gray-500">{node.type}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-gray-500">
                    No pipeline definition available.
                  </p>
                )}
              </CardContent>
            </Card>
          </div>

          <div>
            <Card>
              <CardContent className="p-6">
                <h3 className="font-heading font-semibold text-gray-900 mb-4">
                  Details
                </h3>
                <dl className="space-y-3 text-sm">
                  <div>
                    <dt className="text-gray-500">Author</dt>
                    <dd className="font-medium text-gray-900">
                      {workflow.author?.full_name || "Unknown"}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-gray-500">Category</dt>
                    <dd className="font-medium text-gray-900 capitalize">
                      {workflow.category?.replace("_", " ")}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-gray-500">License</dt>
                    <dd className="font-medium text-gray-900">
                      {workflow.license || "Not specified"}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-gray-500">Visibility</dt>
                    <dd className="font-medium text-gray-900 capitalize">
                      {workflow.visibility}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-gray-500">Created</dt>
                    <dd className="font-medium text-gray-900">
                      {formatDate(workflow.created_at)}
                    </dd>
                  </div>
                </dl>
              </CardContent>
            </Card>

            {workflow.labels && workflow.labels.length > 0 && (
              <Card className="mt-4">
                <CardContent className="p-6">
                  <h3 className="font-heading font-semibold text-gray-900 mb-3">
                    Labels
                  </h3>
                  <div className="flex flex-wrap gap-2">
                    {workflow.labels.map((label: string) => (
                      <Badge key={label} variant="accent">
                        {label}
                      </Badge>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      )}

      {activeTab === "definition" && (
        <Card>
          <CardContent className="p-6">
            <h3 className="font-heading font-semibold text-gray-900 mb-4">
              Workflow Definition (JSON)
            </h3>
            <pre className="text-xs font-mono bg-gray-50 rounded-lg p-4 overflow-auto max-h-[500px]">
              {JSON.stringify(workflow.definition || workflow, null, 2)}
            </pre>
          </CardContent>
        </Card>
      )}

      {activeTab === "executions" && (
        <Card>
          <CardContent className="p-6">
            <h3 className="font-heading font-semibold text-gray-900 mb-4">
              Execution History
            </h3>
            {loadingExecs ? (
              <div className="flex justify-center py-8">
                <Spinner className="h-6 w-6" />
              </div>
            ) : executions.length === 0 ? (
              <p className="text-sm text-gray-500">
                No executions yet. Click &quot;Run Workflow&quot; to execute this workflow.
              </p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-gray-200 text-left text-xs font-medium text-gray-500 uppercase">
                      <th className="pb-3 pr-4">Status</th>
                      <th className="pb-3 pr-4">Started</th>
                      <th className="pb-3 pr-4">Duration</th>
                      <th className="pb-3 pr-4">Logs</th>
                      <th className="pb-3">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {executions.map((exec) => {
                      const duration =
                        exec.started_at && exec.completed_at
                          ? `${((new Date(exec.completed_at).getTime() - new Date(exec.started_at).getTime()) / 1000).toFixed(1)}s`
                          : "—";
                      return (
                        <tr key={exec.id} className="border-b border-gray-50">
                          <td className="py-3 pr-4">
                            <Badge
                              variant={
                                exec.status === "success"
                                  ? "success"
                                  : exec.status === "failed"
                                  ? "danger"
                                  : exec.status === "running"
                                  ? "primary"
                                  : "warning"
                              }
                            >
                              {exec.status}
                            </Badge>
                          </td>
                          <td className="py-3 pr-4 text-gray-600">
                            {exec.started_at ? timeAgo(exec.started_at) : "Queued"}
                          </td>
                          <td className="py-3 pr-4 text-gray-600">{duration}</td>
                          <td className="py-3 pr-4">
                            {exec.logs && exec.logs.length > 0 ? (
                              <span className="text-xs text-gray-500">
                                {exec.logs.length} entries
                              </span>
                            ) : (
                              <span className="text-xs text-gray-400">—</span>
                            )}
                          </td>
                          <td className="py-3">
                            <Button
                              variant="outline"
                              size="sm"
                              onClick={() => {
                                setExecutionResult(exec);
                                setActiveTab("overview");
                              }}
                            >
                              View
                            </Button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {activeTab === "reviews" && (
        <div className="space-y-6">
          {/* Submit Review */}
          <Card>
            <CardContent className="p-6">
              <h3 className="font-heading font-semibold text-gray-900 mb-4">
                Write a Review
              </h3>
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Rating
                </label>
                <div className="flex gap-1">
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button
                      key={star}
                      onClick={() => setReviewRating(star)}
                      className={`text-2xl ${
                        star <= reviewRating ? "text-amber-400" : "text-gray-300"
                      } hover:text-amber-400 transition-colors`}
                    >
                      <StarFilledIcon size={24} />
                    </button>
                  ))}
                </div>
              </div>
              <textarea
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm placeholder:text-gray-400 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20 mb-3"
                rows={3}
                placeholder="Share your experience with this workflow..."
                value={reviewText}
                onChange={(e) => setReviewText(e.target.value)}
              />
              <Button
                size="sm"
                onClick={handleSubmitReview}
                disabled={submittingReview}
              >
                {submittingReview ? "Submitting..." : "Submit Review"}
              </Button>
            </CardContent>
          </Card>

          {/* Reviews List */}
          <Card>
            <CardContent className="p-6">
              <h3 className="font-heading font-semibold text-gray-900 mb-4">
                Reviews ({reviews.length})
              </h3>
              {reviews.length === 0 ? (
                <p className="text-sm text-gray-500">
                  No reviews yet. Be the first to review this workflow!
                </p>
              ) : (
                <div className="space-y-4">
                  {reviews.map((review) => (
                    <div
                      key={review.id}
                      className="border-b border-gray-100 pb-4 last:border-0 last:pb-0"
                    >
                      <div className="flex items-center gap-3 mb-2">
                        <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center text-primary text-sm font-medium">
                          {review.author?.full_name?.charAt(0) || "?"}
                        </div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">
                            {review.author?.full_name || "Anonymous"}
                          </p>
                          <div className="flex items-center gap-2">
                            <span className="text-amber-400 text-sm flex items-center gap-0.5">
                              {Array.from({ length: review.rating }).map((_, i) => (
                                <StarFilledIcon key={i} size={14} />
                              ))}
                              {Array.from({ length: 5 - review.rating }).map((_, i) => (
                                <StarIcon key={i} size={14} className="text-gray-300" />
                              ))}
                            </span>
                            <span className="text-xs text-gray-400">
                              {review.created_at ? timeAgo(review.created_at) : ""}
                            </span>
                          </div>
                        </div>
                      </div>
                      {review.text && (
                        <p className="text-sm text-gray-600 ml-11">{review.text}</p>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </AppLayout>
  );
}
