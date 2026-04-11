"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useAuthStore } from "@/stores/auth";
import { AppLayout } from "@/components/shared/layout";
import { Button, Card, CardContent, Badge, Spinner } from "@/components/ui";
import { api } from "@/lib/api";
import { timeAgo } from "@/lib/utils";
import {
  WorkflowIcon,
  ExecutionIcon,
  PublishIcon,
  StarFilledIcon,
  StarIcon,
  ForkIcon,
  SpecialtyIcon,
} from "@/components/icons";

// Demo data for when API is not connected
const DEMO_RECOMMENDED = [
  {
    id: "1",
    name: "Chest X-Ray AI Pre-Screening",
    description: "Automated pre-screening of chest X-rays for pneumonia, nodules, and cardiomegaly.",
    category: "radiology",
    tags: ["radiology", "chest-xray", "screening"],
    star_count: 142,
    fork_count: 28,
    execution_count: 384,
    author: { full_name: "Dr. Sarah Chen", role: "clinician" },
  },
  {
    id: "2",
    name: "Diabetic Retinopathy Grader",
    description: "Grades DR severity from retinal fundus images with GradCAM explainability.",
    category: "ophthalmology",
    tags: ["ophthalmology", "DR", "fundus"],
    star_count: 98,
    fork_count: 15,
    execution_count: 210,
    author: { full_name: "Dr. Ravi Patel", role: "clinician" },
  },
  {
    id: "3",
    name: "Clinical Document Summarizer",
    description: "Summarizes clinical notes and discharge summaries using medical LLM.",
    category: "cross_specialty",
    tags: ["NLP", "summarization", "LLM"],
    star_count: 176,
    fork_count: 42,
    execution_count: 520,
    author: { full_name: "Alex Rodriguez", role: "developer" },
  },
  {
    id: "4",
    name: "ECG Anomaly Detector",
    description: "Classifies 12-lead ECG for arrhythmias and conduction abnormalities.",
    category: "cardiology",
    tags: ["cardiology", "ECG", "arrhythmia"],
    star_count: 87,
    fork_count: 12,
    execution_count: 156,
    author: { full_name: "Dr. Sarah Chen", role: "clinician" },
  },
];

const RECENT_ACTIVITY = [
  { type: "execution", message: "Chest X-Ray Pre-Screening completed successfully", time: "2 hours ago", status: "success" },
  { type: "workflow", message: "New workflow 'CT PE Detector' published by Dr. Kim", time: "5 hours ago", status: "info" },
  { type: "review", message: "Your workflow received a 5-star review", time: "1 day ago", status: "success" },
  { type: "fork", message: "Alex Rodriguez forked your 'DR Grader' workflow", time: "2 days ago", status: "info" },
];

function WorkflowCard({ workflow }: { workflow: any }) {
  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardContent className="p-5">
        <div className="flex items-start justify-between mb-3">
          <div className="flex items-center gap-2">
            <SpecialtyIcon specialty={workflow.category} size={18} className="text-primary" />
            <Badge variant="primary">{workflow.category}</Badge>
          </div>
          <div className="flex items-center gap-3 text-xs text-gray-400">
            <span className="flex items-center gap-1"><StarIcon size={12} /> {workflow.star_count}</span>
            <span className="flex items-center gap-1"><ForkIcon size={12} /> {workflow.fork_count}</span>
          </div>
        </div>
        <h3 className="font-heading font-semibold text-gray-900 mb-1">{workflow.name}</h3>
        <p className="text-sm text-gray-500 line-clamp-2 mb-3">{workflow.description}</p>
        <div className="flex flex-wrap gap-1.5 mb-3">
          {workflow.tags?.slice(0, 3).map((tag: string) => (
            <span key={tag} className="rounded-full bg-gray-100 px-2 py-0.5 text-xs text-gray-600">
              {tag}
            </span>
          ))}
        </div>
        <div className="flex items-center justify-between pt-3 border-t border-gray-100">
          <div className="flex items-center gap-2">
            <div className="h-6 w-6 rounded-full bg-accent/10 flex items-center justify-center text-accent text-xs font-medium">
              {workflow.author?.full_name?.charAt(0) || "?"}
            </div>
            <span className="text-xs text-gray-500">{workflow.author?.full_name}</span>
          </div>
          <span className="text-xs text-gray-400">{workflow.execution_count} runs</span>
        </div>
      </CardContent>
    </Card>
  );
}

export default function DashboardPage() {
  const { user } = useAuthStore();
  const [workflows, setWorkflows] = useState<any[]>(DEMO_RECOMMENDED);
  const [myWorkflows, setMyWorkflows] = useState<any[]>([]);
  const [executions, setExecutions] = useState<any[]>([]);
  const [recentActivity, setRecentActivity] = useState<any[]>(RECENT_ACTIVITY);

  useEffect(() => {
    // Load recommended / public workflows
    api
      .listWorkflows()
      .then((resp) => {
        const items = resp?.items || [];
        if (items.length > 0) setWorkflows(items);
      })
      .catch(() => {});

    // Load user's own workflows for stats
    api
      .getMyWorkflows()
      .then((data) => {
        if (data) setMyWorkflows(data);
      })
      .catch(() => {});

    // Load recent executions
    api
      .listExecutions()
      .then((resp) => {
        const items = resp?.items || [];
        if (items.length > 0) {
          setExecutions(items);
          // Build activity feed from real executions
          const execActivity = items.slice(0, 4).map((ex: any) => ({
            type: "execution",
            message: `Workflow execution ${ex.status === "SUCCESS" ? "completed successfully" : ex.status}`,
            time: ex.completed_at || ex.started_at || ex.created_at,
            status: ex.status === "SUCCESS" ? "success" : "info",
          }));
          if (execActivity.length > 0) setRecentActivity(execActivity);
        }
      })
      .catch(() => {});
  }, []);

  const totalExecs = executions.length || 0;
  const totalStars = myWorkflows.reduce((sum, w) => sum + (w.star_count || 0), 0);

  const greeting =
    new Date().getHours() < 12
      ? "Good morning"
      : new Date().getHours() < 18
      ? "Good afternoon"
      : "Good evening";

  return (
    <AppLayout>
      {/* Welcome Card */}
      <div className="mb-8 rounded-xl bg-gradient-to-r from-primary to-blue-700 p-8 text-white">
        <h1 className="font-heading text-2xl font-bold">
          {greeting}, {user?.full_name || "Doctor"}
        </h1>
        <p className="mt-1 text-blue-100 text-sm">
          {user?.specialty
            ? `Here's what's new in ${user.specialty.replace("_", " ")}`
            : "Here's your personalized workflow dashboard"}
        </p>
        <div className="mt-6 flex gap-4">
          <Link href="/workflows/new">
            <Button className="bg-white text-primary hover:bg-gray-100" size="sm">
              + New Workflow
            </Button>
          </Link>
          <Link href="/marketplace">
            <Button className="bg-white/20 text-white hover:bg-white/30 border border-white/30" size="sm">
              Browse Marketplace
            </Button>
          </Link>
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-4 gap-4 mb-8">
        {[
          { label: "My Workflows", value: String(myWorkflows.length), Icon: WorkflowIcon, color: "bg-blue-50 text-blue-700" },
          { label: "Executions", value: String(totalExecs), Icon: ExecutionIcon, color: "bg-green-50 text-green-700" },
          { label: "Published", value: String(myWorkflows.filter((w) => w.status === "published").length), Icon: PublishIcon, color: "bg-amber-50 text-amber-700" },
          { label: "Stars Received", value: String(totalStars), Icon: StarFilledIcon, color: "bg-purple-50 text-purple-700" },
        ].map((stat) => (
          <Card key={stat.label}>
            <CardContent className="p-4 flex items-center gap-4">
              <div className={`rounded-lg p-2.5 ${stat.color}`}>
                <stat.Icon size={22} />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900 font-heading">{stat.value}</p>
                <p className="text-xs text-gray-500">{stat.label}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid grid-cols-3 gap-6">
        {/* Recommended Workflows — 2 columns */}
        <div className="col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-heading text-lg font-semibold text-gray-900">
              Recommended for You
            </h2>
            <Link href="/marketplace" className="text-sm text-primary hover:underline">
              View all →
            </Link>
          </div>
          <div className="grid grid-cols-2 gap-4">
            {workflows.slice(0, 4).map((wf) => (
              <Link key={wf.id} href={`/workflows/${wf.id}`}>
                <WorkflowCard workflow={wf} />
              </Link>
            ))}
          </div>
        </div>

        {/* Recent Activity — 1 column */}
        <div>
          <h2 className="font-heading text-lg font-semibold text-gray-900 mb-4">
            Recent Activity
          </h2>
          <Card>
            <CardContent className="p-0">
              {recentActivity.map((activity, i) => (
                <div
                  key={i}
                  className="flex items-start gap-3 p-4 border-b border-gray-50 last:border-0"
                >
                  <div
                    className={`mt-0.5 h-2 w-2 rounded-full flex-shrink-0 ${
                      activity.status === "success" ? "bg-success" : "bg-primary"
                    }`}
                  />
                  <div>
                    <p className="text-sm text-gray-700">{activity.message}</p>
                    <p className="text-xs text-gray-400 mt-0.5">
                      {activity.time && activity.time.includes("T")
                        ? timeAgo(activity.time)
                        : activity.time}
                    </p>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          {/* Trending */}
          <h2 className="font-heading text-lg font-semibold text-gray-900 mt-6 mb-4">
            Trending This Week
          </h2>
          <Card>
            <CardContent className="p-0">
              {[
                { name: "Sepsis Early Warning", cat: "emergency", runs: "1.2K" },
                { name: "Ki-67 Scorer", cat: "pathology", runs: "890" },
                { name: "Fall Risk Predictor", cat: "nursing", runs: "756" },
              ].map((item, i) => (
                <div
                  key={i}
                  className="flex items-center justify-between p-4 border-b border-gray-50 last:border-0"
                >
                  <div className="flex items-center gap-2">
                    <SpecialtyIcon specialty={item.cat} size={16} className="text-primary" />
                    <span className="text-sm font-medium text-gray-700">{item.name}</span>
                  </div>
                  <span className="text-xs text-gray-400">{item.runs} runs</span>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppLayout>
  );
}
