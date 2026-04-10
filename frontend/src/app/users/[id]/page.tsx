"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { AppLayout } from "@/components/shared/layout";
import { Card, CardContent, Badge, Spinner } from "@/components/ui";
import { api } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import { SpecialtyIcon, StarFilledIcon, ForkIcon, ExecutionIcon } from "@/components/icons";

export default function PublicUserProfilePage() {
  const { id } = useParams();
  const [user, setUser] = useState<any>(null);
  const [workflows, setWorkflows] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.getUser(id as string),
      api.listWorkflows().then((all) =>
        all.filter((w: any) => w.author_id === id && w.status === "published")
      ),
    ])
      .then(([userData, userWorkflows]) => {
        setUser(userData);
        setWorkflows(userWorkflows);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) {
    return (
      <AppLayout>
        <div className="flex justify-center py-12">
          <Spinner className="h-8 w-8" />
        </div>
      </AppLayout>
    );
  }

  if (!user) {
    return (
      <AppLayout>
        <div className="text-center py-12">
          <p className="text-gray-500">User not found.</p>
        </div>
      </AppLayout>
    );
  }

  const totalStars = workflows.reduce((sum, w) => sum + (w.star_count || 0), 0);
  const totalRuns = workflows.reduce((sum, w) => sum + (w.execution_count || 0), 0);

  return (
    <AppLayout>
      {/* User Header */}
      <Card className="mb-6">
        <CardContent className="p-8">
          <div className="flex items-start gap-6">
            <div className="h-20 w-20 rounded-full bg-primary/10 flex items-center justify-center text-primary text-3xl font-heading font-bold flex-shrink-0">
              {user.avatar_url ? (
                <img
                  src={user.avatar_url}
                  alt={user.full_name}
                  className="h-20 w-20 rounded-full object-cover"
                />
              ) : (
                user.full_name?.charAt(0) || "?"
              )}
            </div>
            <div className="flex-1">
              <div className="flex items-center gap-3 mb-1">
                <h1 className="font-heading text-2xl font-bold text-gray-900">
                  {user.full_name}
                </h1>
                {user.developer_badge && (
                  <Badge variant="accent">Developer</Badge>
                )}
              </div>
              <div className="flex items-center gap-3 text-sm text-gray-500 mb-3">
                <Badge variant="primary">{user.role}</Badge>
                {user.specialty && (
                  <span className="flex items-center gap-1">
                    <SpecialtyIcon specialty={user.specialty} size={16} />
                    {user.specialty.replace("_", " ")}
                  </span>
                )}
              </div>
              {user.bio && (
                <p className="text-gray-600 max-w-2xl mb-4">{user.bio}</p>
              )}
              <div className="flex gap-6 text-sm">
                <div>
                  <span className="font-semibold text-gray-900">
                    {workflows.length}
                  </span>{" "}
                  <span className="text-gray-500">Published Workflows</span>
                </div>
                <div>
                  <span className="font-semibold text-gray-900">{totalStars}</span>{" "}
                  <span className="text-gray-500">Stars</span>
                </div>
                <div>
                  <span className="font-semibold text-gray-900">{totalRuns}</span>{" "}
                  <span className="text-gray-500">Total Runs</span>
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Published Workflows */}
      <h2 className="font-heading text-lg font-semibold text-gray-900 mb-4">
        Published Workflows
      </h2>
      {workflows.length === 0 ? (
        <Card>
          <CardContent className="p-8 text-center">
            <p className="text-gray-500">
              This user hasn&apos;t published any workflows yet.
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {workflows.map((wf) => (
            <Link key={wf.id} href={`/workflows/${wf.id}`}>
              <Card className="hover:shadow-md transition-shadow h-full">
                <CardContent className="p-5">
                  <div className="flex items-center gap-2 mb-2">
                    <SpecialtyIcon specialty={wf.category} size={18} className="text-primary" />
                    {wf.category && (
                      <Badge variant="primary">{wf.category}</Badge>
                    )}
                  </div>
                  <h3 className="font-heading font-semibold text-gray-900 mb-1">
                    {wf.name}
                  </h3>
                  <p className="text-sm text-gray-500 line-clamp-2 mb-3">
                    {wf.description}
                  </p>
                  <div className="flex items-center gap-4 text-xs text-gray-400 pt-3 border-t border-gray-100">
                    <span className="flex items-center gap-1"><StarFilledIcon size={12} className="text-amber-400" /> {wf.star_count}</span>
                    <span className="flex items-center gap-1"><ForkIcon size={12} /> {wf.fork_count}</span>
                    <span className="flex items-center gap-1"><ExecutionIcon size={12} /> {wf.execution_count} runs</span>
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
