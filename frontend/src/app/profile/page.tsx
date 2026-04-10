"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppLayout } from "@/components/shared/layout";
import {
  Button,
  Card,
  CardContent,
  CardHeader,
  Badge,
  Spinner,
  EmptyState,
} from "@/components/ui";
import { useAuthStore } from "@/stores/auth";
import { api } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import { VerifiedIcon, SpecialtyIcon, StarFilledIcon, ExecutionIcon, ForkIcon } from "@/components/icons";
import Link from "next/link";

export default function ProfilePage() {
  const router = useRouter();
  const { user, isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [workflows, setWorkflows] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"workflows" | "activity">(
    "workflows"
  );

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
      return;
    }
    if (isAuthenticated) {
      api
        .getMyWorkflows()
        .then(setWorkflows)
        .catch(() => setWorkflows([]))
        .finally(() => setLoading(false));
    }
  }, [isAuthenticated, authLoading, router]);

  if (authLoading || !user) {
    return (
      <AppLayout>
        <div className="flex justify-center py-20">
          <Spinner className="h-8 w-8" />
        </div>
      </AppLayout>
    );
  }

  const initials = user.full_name
    .split(" ")
    .map((n) => n[0])
    .join("")
    .toUpperCase()
    .slice(0, 2);

  return (
    <AppLayout>
      {/* Profile Header */}
      <div className="rounded-xl bg-gradient-to-r from-primary to-blue-700 p-8 text-white mb-8">
        <div className="flex items-start gap-6">
          {/* Avatar */}
          <div className="h-24 w-24 rounded-full bg-white/20 flex items-center justify-center text-3xl font-heading font-bold backdrop-blur-sm border-2 border-white/30 shrink-0">
            {user.avatar_url ? (
              <img
                src={user.avatar_url}
                alt={user.full_name}
                className="h-full w-full rounded-full object-cover"
              />
            ) : (
              initials
            )}
          </div>

          {/* Info */}
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-1">
              <h1 className="font-heading text-2xl font-bold">
                {user.full_name}
              </h1>
              {user.developer_badge && (
                <Badge className="bg-amber-400 text-amber-900 border-0 flex items-center gap-1">
                  <VerifiedIcon size={14} /> Verified Developer
                </Badge>
              )}
            </div>
            <div className="flex items-center gap-4 text-blue-100 text-sm">
              <span className="capitalize">{user.role.replace("_", " ")}</span>
              {user.specialty && (
                <>
                  <span>·</span>
                  <span className="flex items-center gap-1">
                    <SpecialtyIcon specialty={user.specialty} size={16} className="text-blue-200" />
                    {user.specialty.replace("_", " ")}
                  </span>
                </>
              )}
              <span>·</span>
              <span>Joined {formatDate(user.created_at || "")}</span>
            </div>
            {user.bio && (
              <p className="mt-3 text-blue-100 text-sm max-w-xl">
                {user.bio}
              </p>
            )}
          </div>

          {/* Actions */}
          <Link href="/settings">
            <Button
              variant="outline"
              className="border-white/30 bg-transparent text-white hover:bg-white/10"
            >
              Edit Profile
            </Button>
          </Link>
        </div>

        {/* Stats */}
        <div className="flex gap-8 mt-6 pt-6 border-t border-white/20">
          <div>
            <p className="text-2xl font-bold">{workflows.length}</p>
            <p className="text-xs text-blue-200">Workflows</p>
          </div>
          <div>
            <p className="text-2xl font-bold">
              {workflows.reduce(
                (sum, w) => sum + (w.execution_count || 0),
                0
              )}
            </p>
            <p className="text-xs text-blue-200">Total Executions</p>
          </div>
          <div>
            <p className="text-2xl font-bold">
              {workflows.reduce((sum, w) => sum + (w.star_count || 0), 0)}
            </p>
            <p className="text-xs text-blue-200">Stars Received</p>
          </div>
          <div>
            <p className="text-2xl font-bold">
              {workflows.reduce((sum, w) => sum + (w.fork_count || 0), 0)}
            </p>
            <p className="text-xs text-blue-200">Forks</p>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 border-b border-gray-200 mb-6">
        {(["workflows", "activity"] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2.5 text-sm font-medium border-b-2 transition-colors capitalize ${
              activeTab === tab
                ? "border-primary text-primary"
                : "border-transparent text-gray-500 hover:text-gray-700"
            }`}
          >
            {tab === "workflows" ? "Published Workflows" : "Recent Activity"}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {activeTab === "workflows" && (
        <div>
          {loading ? (
            <div className="flex justify-center py-12">
              <Spinner className="h-6 w-6" />
            </div>
          ) : workflows.length === 0 ? (
            <EmptyState
              title="No workflows published yet"
              description="Create your first workflow to see it here"
              action={
                <Link href="/workflows/new">
                  <Button>Create Workflow</Button>
                </Link>
              }
            />
          ) : (
            <div className="grid grid-cols-2 gap-4">
              {workflows.map((wf) => (
                <Link key={wf.id} href={`/workflows/${wf.id}`}>
                  <Card className="hover:shadow-md transition-shadow">
                    <CardContent className="p-5">
                      <div className="flex items-start justify-between mb-2">
                        <h3 className="font-heading font-semibold text-gray-900">
                          {wf.name}
                        </h3>
                        <Badge
                          variant={
                            wf.status === "published" ? "success" : "default"
                          }
                        >
                          {wf.status}
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-500 line-clamp-2 mb-3">
                        {wf.description || "No description"}
                      </p>
                      <div className="flex items-center gap-4 text-xs text-gray-400">
                        <span>v{wf.version || "1.0.0"}</span>
                        <span className="flex items-center gap-1"><StarFilledIcon size={12} className="text-amber-400" /> {wf.star_count || 0}</span>
                        <span className="flex items-center gap-1"><ExecutionIcon size={12} /> {wf.execution_count || 0}</span>
                        <span className="flex items-center gap-1"><ForkIcon size={12} /> {wf.fork_count || 0}</span>
                      </div>
                    </CardContent>
                  </Card>
                </Link>
              ))}
            </div>
          )}
        </div>
      )}

      {activeTab === "activity" && (
        <div className="space-y-3">
          {/* Placeholder activity feed */}
          <Card>
            <CardContent className="p-5 text-center text-gray-400 text-sm">
              <p>Activity feed coming soon.</p>
              <p className="text-xs mt-1">
                Track your workflow runs, reviews, and community interactions.
              </p>
            </CardContent>
          </Card>
        </div>
      )}
    </AppLayout>
  );
}
