"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useAuthStore } from "@/stores/auth";
import { Button, Input, Select, Card } from "@/components/ui";
import { AriaLogo } from "@/components/icons/aria-logo";
import { CheckIcon } from "@/components/icons";

const ROLES = [
  { value: "clinician", label: "Clinician / Doctor" },
  { value: "nurse", label: "Nurse" },
  { value: "developer", label: "Developer / Data Scientist" },
  { value: "researcher", label: "Researcher" },
  { value: "admin", label: "Administrator" },
];

const SPECIALTIES = [
  { value: "", label: "Select specialty (optional)" },
  { value: "radiology", label: "Radiology" },
  { value: "pathology", label: "Pathology" },
  { value: "ophthalmology", label: "Ophthalmology" },
  { value: "cardiology", label: "Cardiology" },
  { value: "dermatology", label: "Dermatology" },
  { value: "emergency", label: "Emergency Medicine" },
  { value: "general_practice", label: "General Practice" },
  { value: "nursing", label: "Nursing" },
  { value: "administration", label: "Administration" },
  { value: "research", label: "Research / Data Science" },
  { value: "other", label: "Other" },
];

export default function RegisterPage() {
  const router = useRouter();
  const { register } = useAuthStore();
  const [form, setForm] = useState({
    email: "",
    password: "",
    full_name: "",
    role: "clinician",
    specialty: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await register({
        ...form,
        specialty: form.specialty || undefined,
      });
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  const update = (field: string, value: string) =>
    setForm((prev) => ({ ...prev, [field]: value }));

  return (
    <div className="flex min-h-screen">
      {/* Left side — Branding */}
      <div className="hidden lg:flex lg:flex-1 bg-accent items-center justify-center p-12">
        <div className="max-w-md text-white">
          <div className="flex items-center gap-3 mb-8">
            <AriaLogo size={44} variant="mark" theme="white" />
            <span className="font-heading font-bold text-3xl">ARIA</span>
          </div>
          <h2 className="font-heading text-2xl font-bold mb-4">
            Join the Healthcare AI Community
          </h2>
          <p className="text-teal-100 text-sm leading-relaxed">
            Whether you&apos;re a clinician looking to streamline your practice,
            a developer building healthcare AI, or a researcher pushing boundaries —
            ARIA is your platform.
          </p>
          <div className="mt-8 space-y-3">
            {[
              "Create & share AI workflows",
              "Visual drag-and-drop builder",
              "Medical standards integration",
              "Explainable AI built-in",
            ].map((item) => (
              <div key={item} className="flex items-center gap-2 text-sm text-teal-100">
                <CheckIcon size={14} className="text-white" /> {item}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right side — Form */}
      <div className="flex flex-1 items-center justify-center p-8">
        <Card className="w-full max-w-md p-8">
          <div className="text-center mb-8">
            <h1 className="font-heading text-2xl font-bold text-gray-900">Create your account</h1>
            <p className="text-sm text-gray-500 mt-1">Get started with ARIA in seconds</p>
          </div>

          {error && (
            <div className="mb-4 rounded-md bg-red-50 border border-red-200 p-3 text-sm text-red-700">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Full Name"
              placeholder="Dr. Sarah Chen"
              value={form.full_name}
              onChange={(e) => update("full_name", e.target.value)}
              required
            />
            <Input
              label="Email"
              type="email"
              placeholder="you@hospital.org"
              value={form.email}
              onChange={(e) => update("email", e.target.value)}
              required
            />
            <Input
              label="Password"
              type="password"
              placeholder="Minimum 8 characters"
              value={form.password}
              onChange={(e) => update("password", e.target.value)}
              required
              minLength={8}
            />
            <Select
              label="Role"
              options={ROLES}
              value={form.role}
              onChange={(e) => update("role", e.target.value)}
            />
            <Select
              label="Specialty"
              options={SPECIALTIES}
              value={form.specialty}
              onChange={(e) => update("specialty", e.target.value)}
            />
            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? "Creating account..." : "Create Account"}
            </Button>
          </form>

          <div className="mt-6 text-center text-sm text-gray-500">
            Already have an account?{" "}
            <Link href="/login" className="text-primary font-medium hover:underline">
              Sign in
            </Link>
          </div>
        </Card>
      </div>
    </div>
  );
}
