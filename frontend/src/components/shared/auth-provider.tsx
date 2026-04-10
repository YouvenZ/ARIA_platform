"use client";

import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { useAuthStore } from "@/stores/auth";
import { Spinner } from "@/components/ui";

// Routes that don't require authentication
const PUBLIC_ROUTES = ["/", "/login", "/register"];

// Routes that authenticated users should be redirected away from
const AUTH_ROUTES = ["/login", "/register"];

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, isLoading, loadUser } = useAuthStore();
  const pathname = usePathname();
  const router = useRouter();

  // Load user on mount
  useEffect(() => {
    loadUser();
  }, [loadUser]);

  // Handle redirects
  useEffect(() => {
    if (isLoading) return;

    const isPublic = PUBLIC_ROUTES.includes(pathname);
    const isAuthRoute = AUTH_ROUTES.includes(pathname);

    // Redirect authenticated users away from login/register
    if (isAuthenticated && isAuthRoute) {
      router.replace("/dashboard");
      return;
    }

    // Redirect unauthenticated users to login (unless on public route)
    if (!isAuthenticated && !isPublic) {
      router.replace("/login");
      return;
    }
  }, [isAuthenticated, isLoading, pathname, router]);

  // Show loading spinner while checking auth
  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-50">
        <div className="text-center">
          <div className="flex h-12 w-12 mx-auto items-center justify-center rounded-xl bg-primary text-white font-heading font-bold text-xl mb-4">
            A
          </div>
          <Spinner className="h-6 w-6 mx-auto" />
          <p className="text-sm text-gray-400 mt-3">Loading ARIA...</p>
        </div>
      </div>
    );
  }

  // On protected routes, don't render until auth is confirmed
  const isPublic = PUBLIC_ROUTES.includes(pathname);
  if (!isAuthenticated && !isPublic) {
    return null;
  }

  return <>{children}</>;
}
