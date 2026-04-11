"use client";

import { Card, CardContent, Badge } from "@/components/ui";

// ── Node type color map ─────────────────────────────────────────────────────

export const NODE_RESULT_COLORS: Record<string, string> = {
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

// ── NodeResultCard ──────────────────────────────────────────────────────────

export function NodeResultCard({ nodeId, result }: { nodeId: string; result: any }) {
  const type = result?.type || "unknown";
  const color = NODE_RESULT_COLORS[type] || "#94a3b8";

  if (type === "llm") {
    return (
      <div className="rounded-lg border border-teal-200 bg-teal-50/50 p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="rounded px-2 py-0.5 text-white text-xs font-medium" style={{ backgroundColor: color }}>LLM</span>
          <span className="text-xs text-gray-500 font-mono">{nodeId}</span>
          {result.model && <span className="text-xs text-gray-400">&middot; {result.model}</span>}
          {result.provider && (
            <span className="rounded bg-teal-100 text-teal-700 px-1.5 py-0.5 text-[10px] font-medium ml-auto">{result.provider}</span>
          )}
        </div>
        <div className="bg-white rounded border border-teal-100 p-3 text-xs text-gray-700 whitespace-pre-wrap max-h-52 overflow-y-auto font-mono leading-relaxed">
          {result.output || "No output"}
        </div>
        {result.note && <p className="text-xs text-amber-600 mt-1 italic">{result.note}</p>}
        {(result.input_tokens || result.output_tokens) ? (
          <p className="text-xs text-gray-400 mt-1">{result.input_tokens} in &middot; {result.output_tokens} out tokens</p>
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
          <span className="text-xs text-gray-400">&middot; {result.model || result.model_type}</span>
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
          <p className="text-xs text-gray-400 mt-1">{result.inference_time_ms} ms &middot; {result.weights_status}</p>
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
          <span className="text-xs text-gray-400">&middot; {result.method}</span>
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
              <p key={i} className="font-mono">{r} &rarr; {result.flags?.[i]}</p>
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

// ── PipelineResultsPanel ────────────────────────────────────────────────────

export function PipelineResultsPanel({ outputs }: { outputs: any }) {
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

      {(pipelineOutputs.prediction || pipelineOutputs.priority || metadata) && (
        <div className="flex flex-wrap gap-2 mb-3">
          {pipelineOutputs.prediction && (
            <span className="rounded-full bg-indigo-100 text-indigo-700 px-2 py-0.5 text-xs font-medium">
              {pipelineOutputs.prediction}
              {pipelineOutputs.confidence != null && ` \u00B7 ${(pipelineOutputs.confidence * 100).toFixed(1)}%`}
            </span>
          )}
          {pipelineOutputs.priority && pipelineOutputs.priority !== "normal" && (
            <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${pipelineOutputs.priority === "urgent" ? "bg-red-100 text-red-700" : "bg-amber-100 text-amber-700"}`}>
              {pipelineOutputs.priority}
            </span>
          )}
          {metadata && (
            <span className="rounded-full bg-gray-100 text-gray-500 px-2 py-0.5 text-xs">
              {metadata.nodes_completed}/{metadata.total_nodes} nodes &middot; {metadata.total_time_ms}ms
            </span>
          )}
        </div>
      )}

      <div className="space-y-2 max-h-96 overflow-y-auto pr-1">
        {Object.entries(nodeResults).map(([nodeId, result]) => (
          <NodeResultCard key={nodeId} nodeId={nodeId} result={result} />
        ))}
      </div>
    </div>
  );
}

// ── ExecutionResultBanner ───────────────────────────────────────────────────

export function ExecutionResultBanner({ result }: { result: any }) {
  if (!result) return null;
  const nodeResults = result.outputs?.node_results || {};
  const pipelineOutputs = result.outputs?.pipeline_outputs || {};
  const metadata = result.outputs?.pipeline_metadata;
  const hasNodes = Object.keys(nodeResults).length > 0;

  return (
    <Card className="mb-6 border-green-200 bg-green-50/60">
      <CardContent className="p-4">
        <div className="flex items-center gap-3 mb-3">
          <Badge variant="success">Pipeline Complete</Badge>
          <span className="text-sm text-gray-600">Status: {result.status}</span>
          {metadata && (
            <span className="text-xs text-gray-400 ml-auto">
              {metadata.nodes_completed}/{metadata.total_nodes} nodes &middot; {metadata.total_time_ms} ms
            </span>
          )}
        </div>

        <div className="flex flex-wrap gap-2 mb-3">
          {pipelineOutputs.prediction && (
            <span className="rounded-full bg-indigo-100 text-indigo-700 px-2.5 py-0.5 text-xs font-medium">
              {pipelineOutputs.prediction}
              {pipelineOutputs.confidence != null && ` \u00B7 ${(pipelineOutputs.confidence * 100).toFixed(1)}%`}
            </span>
          )}
          {pipelineOutputs.priority && pipelineOutputs.priority !== "normal" && (
            <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${pipelineOutputs.priority === "urgent" ? "bg-red-100 text-red-700" : "bg-amber-100 text-amber-700"}`}>
              {pipelineOutputs.priority}
            </span>
          )}
        </div>

        {hasNodes && (
          <div className="space-y-2 max-h-[480px] overflow-y-auto">
            {Object.entries(nodeResults).map(([nid, res]) => (
              <NodeResultCard key={nid} nodeId={nid} result={res} />
            ))}
          </div>
        )}

        {!hasNodes && (
          <pre className="text-xs font-mono bg-white rounded p-3 border border-green-200 overflow-auto max-h-48">
            {JSON.stringify(result.outputs || result, null, 2)}
          </pre>
        )}
      </CardContent>
    </Card>
  );
}
