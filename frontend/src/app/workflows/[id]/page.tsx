"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { AppLayout } from "@/components/shared/layout";
import { Button, Card, CardContent, Badge, Spinner } from "@/components/ui";
import { api } from "@/lib/api";
import { SPECIALTY_ICONS, formatDate, timeAgo, NODE_TYPE_COLORS } from "@/lib/utils";

export default function WorkflowDetailPage() {
  const { id } = useParams();
  const router = useRouter();
  const [workflow, setWorkflow] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [executing, setExecuting] = useState(false);
  const [executionResult, setExecutionResult] = useState<any>(null);
  const [activeTab, setActiveTab] = useState("overview");
  const [executions, setExecutions] = useState<any[]>([]);
  const [loadingExecs, setLoadingExecs] = useState(false);

  useEffect(() => {
    api
      .getWorkflow(id as string)
      .then(setWorkflow)
      .catch(() => router.push("/workflows"))
      .finally(() => setLoading(false));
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

  const handleExecute = async () => {
    setExecuting(true);
    try {
      const result = await api.executeWorkflow(workflow.id);
      setExecutionResult(result);
    } catch (err) {
      alert("Execution failed. Is the backend running?");
    } finally {
      setExecuting(false);
    }
  };

  const handleFork = async () => {
    try {
      const forked = await api.forkWorkflow(workflow.id);
      router.push(`/workflows/${forked.id}`);
    } catch (err) {
      alert("Fork failed");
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
              <span className="text-2xl">{SPECIALTY_ICONS[workflow.category] || "⚡"}</span>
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
              <span>⭐ {workflow.star_count}</span>
              <span>·</span>
              <span>🔄 {workflow.fork_count} forks</span>
              <span>·</span>
              <span>▶️ {workflow.execution_count} runs</span>
              <span>·</span>
              <span>Updated {formatDate(workflow.updated_at)}</span>
            </div>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" onClick={handleFork}>
              🔄 Fork
            </Button>
            <Button size="sm" onClick={handleExecute} disabled={executing}>
              {executing ? "Running..." : "▶ Run Workflow"}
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
        <Card className="mb-6 border-green-200 bg-green-50">
          <CardContent className="p-4">
            <div className="flex items-center gap-2 mb-2">
              <Badge variant="success">Execution Complete</Badge>
              <span className="text-sm text-gray-600">
                Status: {executionResult.status}
              </span>
            </div>
            <pre className="text-xs font-mono bg-white rounded p-3 border border-green-200 overflow-auto max-h-60">
              {JSON.stringify(executionResult, null, 2)}
            </pre>
          </CardContent>
        </Card>
      )}

      {/* Tabs */}
      <div className="border-b border-gray-200 mb-6">
        <div className="flex gap-6">
          {["overview", "definition", "executions"].map((tab) => (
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
    </AppLayout>
  );
}
