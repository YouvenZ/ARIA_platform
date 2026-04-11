"use client";

import { useEffect, useRef, useState } from "react";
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
import { NodeResultCard, ExecutionResultBanner } from "@/components/shared/pipeline-results";

// ─────────────────────────────────────────────────────────────────────────────

const ACCEPTED_TYPES = ".pdf,.png,.jpg,.jpeg,.gif,.webp,.csv,.txt,.md,.json";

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

  // File upload state
  const [showRunPanel, setShowRunPanel] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState<File[]>([]);
  const [freeText, setFreeText] = useState("");
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);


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
        .then((resp) => setExecutions(resp?.items || []))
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
      let result;
      if (uploadedFiles.length > 0) {
        // Use upload-and-run endpoint
        result = await api.uploadAndRun(uploadedFiles, workflow.id, freeText ? { clinical_note: freeText } : undefined);
      } else if (freeText.trim()) {
        // Text-only execution
        result = await api.executeWorkflow(workflow.id, { clinical_note: freeText });
      } else {
        // Demo mode — no inputs
        result = await api.executeWorkflow(workflow.id);
      }
      setExecutionResult(result);
      setShowRunPanel(false);
      setUploadedFiles([]);
      setFreeText("");
      toast({ title: "Workflow executed successfully", variant: "success" });
    } catch {
      toast({ title: "Execution failed", description: "Is the backend running?", variant: "error" });
    } finally {
      setExecuting(false);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files) setUploadedFiles((prev) => [...prev, ...Array.from(files)]);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const files = e.dataTransfer.files;
    if (files) setUploadedFiles((prev) => [...prev, ...Array.from(files)]);
  };

  const removeFile = (index: number) => {
    setUploadedFiles((prev) => prev.filter((_, i) => i !== index));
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
            <Button size="sm" onClick={() => setShowRunPanel(!showRunPanel)} disabled={executing}>
              {executing ? "Running..." : <><ExecutionIcon size={14} className="inline mr-1" /> Run Workflow</>}
            </Button>
          </div>
        </div>
      </div>

      {/* Run Panel — file upload + text input */}
      {showRunPanel && (
        <Card className="mb-6 border-primary/30 bg-primary/5">
          <CardContent className="p-6">
            <h3 className="font-heading font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <ExecutionIcon size={16} className="text-primary" /> Run Workflow
            </h3>

            {/* Drop zone */}
            <div
              className={`border-2 border-dashed rounded-lg p-6 text-center mb-4 transition-colors cursor-pointer ${
                isDragging ? "border-primary bg-primary/10" : "border-gray-300 hover:border-primary/60"
              }`}
              onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
              onDragLeave={() => setIsDragging(false)}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
            >
              <p className="text-sm text-gray-600">
                <span className="font-medium text-primary">Click to upload</span> or drag &amp; drop
              </p>
              <p className="text-xs text-gray-400 mt-1">PDF, PNG, JPG, CSV, TXT, JSON — up to 50 MB each</p>
              <input
                ref={fileInputRef}
                type="file"
                multiple
                accept={ACCEPTED_TYPES}
                className="hidden"
                onChange={handleFileChange}
              />
            </div>

            {/* File list */}
            {uploadedFiles.length > 0 && (
              <div className="flex flex-wrap gap-2 mb-4">
                {uploadedFiles.map((file, i) => (
                  <span key={i} className="flex items-center gap-1 rounded-full bg-white border px-3 py-1 text-xs text-gray-700">
                    {file.name} ({(file.size / 1024).toFixed(0)} KB)
                    <button onClick={() => removeFile(i)} className="ml-1 text-gray-400 hover:text-red-500">✕</button>
                  </span>
                ))}
              </div>
            )}

            {/* Free text input */}
            <textarea
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm placeholder:text-gray-400 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20 mb-4"
              rows={4}
              placeholder="Paste clinical note, lab results, or any text here (optional if uploading files)…"
              value={freeText}
              onChange={(e) => setFreeText(e.target.value)}
            />

            <div className="flex gap-3">
              <Button size="sm" onClick={handleExecute} disabled={executing}>
                {executing ? <><Spinner className="w-4 h-4 inline mr-2" />Running…</> : "Run Now"}
              </Button>
              <Button size="sm" variant="ghost" onClick={() => { setShowRunPanel(false); setUploadedFiles([]); setFreeText(""); }}>
                Cancel
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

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
