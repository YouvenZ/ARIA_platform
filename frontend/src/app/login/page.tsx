"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useAuthStore } from "@/stores/auth";
import { Button, Input, Card } from "@/components/ui";
import { AriaLogo } from "@/components/icons/aria-logo";
import { CheckIcon } from "@/components/icons";

export default function LoginPage() {
  const router = useRouter();
  const { login } = useAuthStore();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(email, password);
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen">
      {/* Left side — Branding */}
      <div className="hidden lg:flex lg:flex-1 bg-primary items-center justify-center p-12">
        <div className="max-w-md text-white">
          <div className="flex items-center gap-3 mb-8">
            <AriaLogo size={44} variant="mark" theme="white" />
            <span className="font-heading font-bold text-3xl">ARIA</span>
          </div>
          <h2 className="font-heading text-2xl font-bold mb-4">
            Your AI Workflow Companion for Healthcare
          </h2>
          <p className="text-blue-100 text-sm leading-relaxed">
            Build, discover, and automate AI-powered clinical workflows.
            From radiology pre-screening to pathology analysis — ARIA puts
            healthcare AI in the hands of those who need it most.
          </p>
          <div className="mt-8 grid grid-cols-2 gap-4">
            {["DICOM", "HL7 FHIR", "PACS", "XAI"].map((std) => (
              <div key={std} className="rounded-lg bg-white/10 px-3 py-2 text-sm text-blue-100 flex items-center gap-2">
                <CheckIcon size={14} className="text-white" /> {std} Support
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right side — Form */}
      <div className="flex flex-1 items-center justify-center p-8">
        <Card className="w-full max-w-md p-8">
          <div className="text-center mb-8">
            <h1 className="font-heading text-2xl font-bold text-gray-900">Welcome back</h1>
            <p className="text-sm text-gray-500 mt-1">Sign in to your ARIA account</p>
          </div>

          {error && (
            <div className="mb-4 rounded-md bg-red-50 border border-red-200 p-3 text-sm text-red-700">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Email"
              type="email"
              placeholder="you@hospital.org"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
            <Input
              label="Password"
              type="password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? "Signing in..." : "Sign In"}
            </Button>
          </form>

          <div className="mt-6 text-center text-sm text-gray-500">
            Don&apos;t have an account?{" "}
            <Link href="/register" className="text-primary font-medium hover:underline">
              Create one
            </Link>
          </div>

          {/* Demo login */}
          <div className="mt-4 pt-4 border-t border-gray-100">
            <p className="text-xs text-gray-400 text-center mb-2">Quick demo access</p>
            <Button
              variant="outline"
              className="w-full"
              onClick={() => {
                setEmail("demo@aria.health");
                setPassword("password123");
              }}
            >
              Fill Demo Credentials
            </Button>
          </div>
        </Card>
      </div>
    </div>
  );
}
