"use client";

import { useState, useCallback, useRef } from "react";
import { useRouter } from "next/navigation";
import ReactFlow, {
  addEdge,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  Connection,
  Edge,
  Node,
  Panel,
} from "reactflow";
import "reactflow/dist/style.css";
import { AppLayout } from "@/components/shared/layout";
import { Button, Input, Card, CardContent, Textarea, Badge } from "@/components/ui";
import { NODE_TYPE_COLORS } from "@/lib/utils";
import { api } from "@/lib/api";
import { useToast } from "@/components/shared/toast-provider";
import { DownloadIcon, ShareIcon } from "@/components/icons";

// Custom Node Component
function WorkflowNode({ data }: { data: any }) {
  return (
    <div
      className="rounded-lg border-2 bg-white px-4 py-3 min-w-[160px] shadow-sm"
      style={{ borderColor: NODE_TYPE_COLORS[data.nodeType] || "#e2e8f0" }}
    >
      <div className="flex items-center gap-2 mb-1">
        <div
          className="h-3 w-3 rounded-full"
          style={{ backgroundColor: NODE_TYPE_COLORS[data.nodeType] || "#94a3b8" }}
        />
        <span className="text-[10px] font-medium text-gray-400 uppercase">
          {data.nodeType}
        </span>
      </div>
      <p className="text-sm font-medium text-gray-900">{data.label}</p>
      {data.description && (
        <p className="text-xs text-gray-500 mt-1 line-clamp-2">{data.description}</p>
      )}
    </div>
  );
}

const nodeTypes = { workflowNode: WorkflowNode };

const NODE_PALETTE = [
  { type: "dicom_op", label: "DICOM Input/Output", category: "Medical Standards" },
  { type: "hl7_fhir", label: "HL7 FHIR", category: "Medical Standards" },
  { type: "python", label: "Python Script", category: "Code" },
  { type: "javascript", label: "JavaScript", category: "Code" },
  { type: "pytorch_model", label: "PyTorch Model", category: "AI Models" },
  { type: "sklearn_model", label: "scikit-learn Model", category: "AI Models" },
  { type: "llm", label: "LLM / Language Model", category: "AI Models" },
  { type: "captum", label: "XAI (Captum)", category: "AI Models" },
  { type: "rule_engine", label: "Rule Engine", category: "Logic" },
  { type: "data_transform", label: "Data Transform", category: "Data" },
  { type: "notification", label: "Notification", category: "I/O" },
  { type: "human_review", label: "Human Review", category: "I/O" },
  { type: "api_call", label: "API Call", category: "I/O" },
];

const CATEGORIES = Array.from(new Set(NODE_PALETTE.map((n) => n.category)));

let nodeIdCounter = 1;

export default function WorkflowBuilderPage() {
  const router = useRouter();
  const { toast } = useToast();
  const reactFlowWrapper = useRef<HTMLDivElement>(null);
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [workflowName, setWorkflowName] = useState("Untitled Workflow");
  const [workflowDesc, setWorkflowDesc] = useState("");
  const [workflowCategory, setWorkflowCategory] = useState("");
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);
  const [showYaml, setShowYaml] = useState(false);
  const [saving, setSaving] = useState(false);
  const [validationError, setValidationError] = useState<string | null>(null);

  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  const onDragOver = useCallback((event: React.DragEvent) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = "move";
  }, []);

  const onDrop = useCallback(
    (event: React.DragEvent) => {
      event.preventDefault();

      const type = event.dataTransfer.getData("application/nodeType");
      const label = event.dataTransfer.getData("application/nodeLabel");

      if (!type || !reactFlowWrapper.current) return;

      const bounds = reactFlowWrapper.current.getBoundingClientRect();
      const position = {
        x: event.clientX - bounds.left - 80,
        y: event.clientY - bounds.top - 20,
      };

      const newNode: Node = {
        id: `node_${nodeIdCounter++}`,
        type: "workflowNode",
        position,
        data: {
          label,
          nodeType: type,
          config: {},
        },
      };

      setNodes((nds) => nds.concat(newNode));
    },
    [setNodes]
  );

  const onNodeClick = useCallback((_: any, node: Node) => {
    setSelectedNode(node);
  }, []);

  const generateYAML = () => {
    const workflow = {
      workflow: {
        name: workflowName,
        description: workflowDesc,
        version: "1.0.0",
        nodes: nodes.map((n) => ({
          id: n.id,
          type: n.data.nodeType,
          label: n.data.label,
          config: n.data.config || {},
        })),
        edges: edges.map((e) => ({
          source: e.source,
          target: e.target,
        })),
      },
    };
    return JSON.stringify(workflow, null, 2);
  };

  const handleSave = async () => {
    // Validate workflow before saving
    setValidationError(null);
    if (!workflowName.trim() || workflowName.trim() === "Untitled Workflow") {
      setValidationError("Please give your workflow a name.");
      return;
    }
    if (nodes.length === 0) {
      setValidationError("Add at least one node to your workflow before saving.");
      return;
    }

    setSaving(true);
    try {
      const wfNodes = nodes.map((n) => ({
        node_id: n.id,
        type: n.data.nodeType,
        label: n.data.label,
        config: n.data.config || {},
        position_x: n.position.x,
        position_y: n.position.y,
      }));
      const wfEdges = edges.map((e) => ({
        source_node_id: e.source,
        target_node_id: e.target,
      }));

      await api.createWorkflow({
        name: workflowName,
        description: workflowDesc,
        category: workflowCategory || null,
        nodes: wfNodes,
        edges: wfEdges,
        tags: [],
      });
      router.push("/workflows");
    } catch (err) {
      toast({ title: "Save failed", description: "Is the backend running?", variant: "error" });
    } finally {
      setSaving(false);
    }
  };

  const handleExportJSON = () => {
    const data = generateYAML();
    const blob = new Blob([data], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${workflowName.replace(/\s+/g, "_").toLowerCase()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleImportJSON = () => {
    const input = document.createElement("input");
    input.type = "file";
    input.accept = ".json";
    input.onchange = async (e) => {
      const file = (e.target as HTMLInputElement).files?.[0];
      if (!file) return;
      try {
        const text = await file.text();
        const parsed = JSON.parse(text);
        const wf = parsed.workflow || parsed;
        if (wf.name) setWorkflowName(wf.name);
        if (wf.description) setWorkflowDesc(wf.description);
        if (wf.nodes && Array.isArray(wf.nodes)) {
          const importedNodes: Node[] = wf.nodes.map((n: any, i: number) => ({
            id: n.id || `node_${++nodeIdCounter}`,
            type: "workflowNode",
            position: { x: n.position_x ?? i * 200, y: n.position_y ?? 100 },
            data: {
              label: n.label || n.id,
              nodeType: n.type,
              config: n.config || {},
            },
          }));
          setNodes(importedNodes);
        }
        if (wf.edges && Array.isArray(wf.edges)) {
          const importedEdges: Edge[] = wf.edges.map((e: any, i: number) => ({
            id: `edge_import_${i}`,
            source: e.source || e.source_node_id,
            target: e.target || e.target_node_id,
          }));
          setEdges(importedEdges);
        }
        setValidationError(null);
      } catch {
        toast({ title: "Import failed", description: "Invalid JSON file.", variant: "error" });
      }
    };
    input.click();
  };

  return (
    <AppLayout>
      {/* Toolbar */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <input
            type="text"
            value={workflowName}
            onChange={(e) => { setWorkflowName(e.target.value); setValidationError(null); }}
            className="text-xl font-heading font-bold text-gray-900 bg-transparent border-none outline-none focus:ring-0 p-0"
          />
          <Badge variant="warning">Draft</Badge>
          <select
            value={workflowCategory}
            onChange={(e) => setWorkflowCategory(e.target.value)}
            className="rounded-md border border-gray-200 px-2 py-1 text-xs text-gray-600 bg-white focus:outline-none focus:ring-1 focus:ring-primary/20"
          >
            <option value="">Category...</option>
            {["radiology","pathology","ophthalmology","cardiology","dermatology","emergency","nursing","general_practice","administration","research","cross_specialty"].map((c) => (
              <option key={c} value={c}>{c.replace(/_/g," ")}</option>
            ))}
          </select>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm" onClick={handleImportJSON}>
            <DownloadIcon size={14} className="inline mr-1" /> Import
          </Button>
          <Button variant="outline" size="sm" onClick={handleExportJSON}>
            <ShareIcon size={14} className="inline mr-1" /> Export
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setShowYaml(!showYaml)}
          >
            {showYaml ? "Visual" : "< > JSON"}
          </Button>
          <Button size="sm" onClick={handleSave} disabled={saving}>
            {saving ? "Saving..." : "Save Workflow"}
          </Button>
        </div>
      </div>

      {/* Validation Error */}
      {validationError && (
        <div className="mb-4 rounded-lg bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
          {validationError}
        </div>
      )}

      <div className="flex gap-4 h-[calc(100vh-200px)]">
        {/* Node Palette */}
        <Card className="w-56 flex-shrink-0 overflow-y-auto">
          <CardContent className="p-3">
            <p className="text-xs font-semibold text-gray-500 uppercase mb-3">Node Palette</p>
            {CATEGORIES.map((cat) => (
              <div key={cat} className="mb-4">
                <p className="text-xs font-medium text-gray-400 mb-2">{cat}</p>
                {NODE_PALETTE.filter((n) => n.category === cat).map((node) => (
                  <div
                    key={node.type}
                    draggable
                    onDragStart={(e) => {
                      e.dataTransfer.setData("application/nodeType", node.type);
                      e.dataTransfer.setData("application/nodeLabel", node.label);
                    }}
                    className="flex items-center gap-2 rounded-md border border-gray-200 px-3 py-2 mb-1.5 cursor-grab hover:bg-gray-50 active:cursor-grabbing"
                  >
                    <div
                      className="h-2.5 w-2.5 rounded-full flex-shrink-0"
                      style={{ backgroundColor: NODE_TYPE_COLORS[node.type] || "#94a3b8" }}
                    />
                    <span className="text-xs text-gray-700">{node.label}</span>
                  </div>
                ))}
              </div>
            ))}
          </CardContent>
        </Card>

        {/* Canvas */}
        {showYaml ? (
          <Card className="flex-1">
            <CardContent className="p-4 h-full">
              <pre className="text-xs font-mono text-gray-700 overflow-auto h-full whitespace-pre-wrap bg-gray-50 rounded-md p-4">
                {generateYAML()}
              </pre>
            </CardContent>
          </Card>
        ) : (
          <div ref={reactFlowWrapper} className="flex-1 rounded-lg border border-gray-200 bg-white overflow-hidden">
            <ReactFlow
              nodes={nodes}
              edges={edges}
              onNodesChange={onNodesChange}
              onEdgesChange={onEdgesChange}
              onConnect={onConnect}
              onDragOver={onDragOver}
              onDrop={onDrop}
              onNodeClick={onNodeClick}
              nodeTypes={nodeTypes}
              fitView
            >
              <Background gap={20} size={1} color="#f1f5f9" />
              <Controls />
              <MiniMap
                style={{ height: 100, width: 150 }}
                nodeColor={(n) => NODE_TYPE_COLORS[n.data?.nodeType] || "#94a3b8"}
              />
              {nodes.length === 0 && (
                <Panel position="top-center">
                  <div className="mt-32 text-center">
                    <p className="text-gray-400 text-sm">
                      Drag nodes from the palette to start building your workflow
                    </p>
                  </div>
                </Panel>
              )}
            </ReactFlow>
          </div>
        )}

        {/* Node Inspector */}
        {selectedNode && !showYaml && (
          <Card className="w-72 flex-shrink-0 overflow-y-auto">
            <CardContent className="p-4">
              <div className="flex items-center justify-between mb-4">
                <p className="text-xs font-semibold text-gray-500 uppercase">
                  Node Inspector
                </p>
                <button
                  onClick={() => setSelectedNode(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  ✕
                </button>
              </div>
              <Input
                label="Label"
                value={selectedNode.data.label || ""}
                onChange={(e) => {
                  setNodes((nds) =>
                    nds.map((n) =>
                      n.id === selectedNode.id
                        ? { ...n, data: { ...n.data, label: e.target.value } }
                        : n
                    )
                  );
                }}
              />
              <div className="mt-3">
                <Badge
                  variant="primary"
                  className="text-xs"
                >
                  {selectedNode.data.nodeType}
                </Badge>
              </div>
              <div className="mt-4">
                <Textarea
                  label="Description"
                  rows={3}
                  placeholder="What does this node do?"
                  value={selectedNode.data.description || ""}
                  onChange={(e) => {
                    setNodes((nds) =>
                      nds.map((n) =>
                        n.id === selectedNode.id
                          ? { ...n, data: { ...n.data, description: e.target.value } }
                          : n
                      )
                    );
                  }}
                />
              </div>
              <div className="mt-4">
                <Textarea
                  label="Configuration (JSON)"
                  rows={6}
                  className="font-mono text-xs"
                  placeholder='{"model": "chexnet-v2"}'
                  value={
                    selectedNode.data.config
                      ? JSON.stringify(selectedNode.data.config, null, 2)
                      : ""
                  }
                  onChange={(e) => {
                    try {
                      const config = JSON.parse(e.target.value);
                      setNodes((nds) =>
                        nds.map((n) =>
                          n.id === selectedNode.id
                            ? { ...n, data: { ...n.data, config } }
                            : n
                        )
                      );
                    } catch {
                      // Invalid JSON — ignore
                    }
                  }}
                />
              </div>
              <Button
                variant="danger"
                size="sm"
                className="mt-4 w-full"
                onClick={() => {
                  setNodes((nds) => nds.filter((n) => n.id !== selectedNode.id));
                  setEdges((eds) =>
                    eds.filter(
                      (e) =>
                        e.source !== selectedNode.id && e.target !== selectedNode.id
                    )
                  );
                  setSelectedNode(null);
                }}
              >
                Delete Node
              </Button>
            </CardContent>
          </Card>
        )}
      </div>
    </AppLayout>
  );
}
