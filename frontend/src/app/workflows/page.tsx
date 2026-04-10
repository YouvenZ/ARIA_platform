"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AppLayout } from "@/components/shared/layout";
import { Button, Card, CardContent, Badge, EmptyState, Spinner } from "@/components/ui";
import { api } from "@/lib/api";
import { timeAgo } from "@/lib/utils";
import { SpecialtyIcon, StarFilledIcon } from "@/components/icons";

export default function WorkflowsListPage() {
  const [workflows, setWorkflows] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getMyWorkflows()
      .then(setWorkflows)
      .catch(() => setWorkflows([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <AppLayout>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="font-heading text-2xl font-bold text-gray-900">My Workflows</h1>
          <p className="text-sm text-gray-500 mt-1">
            Manage and edit your workflow pipelines
          </p>
        </div>
        <Link href="/workflows/new">
          <Button>+ New Workflow</Button>
        </Link>
      </div>

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner className="h-8 w-8" />
        </div>
      ) : workflows.length === 0 ? (
        <EmptyState
          title="No workflows yet"
          description="Create your first AI workflow to get started"
          action={
            <Link href="/workflows/new">
              <Button>Create Workflow</Button>
            </Link>
          }
        />
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {workflows.map((wf) => (
            <Link key={wf.id} href={`/workflows/${wf.id}`}>
              <Card className="hover:shadow-md transition-shadow">
                <CardContent className="p-5 flex items-center justify-between">
                  <div className="flex items-center gap-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10 text-primary">
                      <SpecialtyIcon specialty={wf.category} size={20} />
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-900">{wf.name}</h3>
                      <p className="text-sm text-gray-500 line-clamp-1">
                        {wf.description || "No description"}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <Badge
                      variant={
                        wf.status === "published"
                          ? "success"
                          : wf.status === "draft"
                          ? "warning"
                          : "default"
                      }
                    >
                      {wf.status}
                    </Badge>
                    <span className="text-xs text-gray-400">v{wf.version}</span>
                    <span className="text-xs text-gray-400 flex items-center gap-1">
                      <StarFilledIcon size={12} className="text-amber-400" /> {wf.star_count} · {wf.execution_count} runs
                    </span>
                    <span className="text-xs text-gray-400">
                      {timeAgo(wf.created_at)}
                    </span>
                  </div>
                </CardContent>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </AppLayout>
  );
}
