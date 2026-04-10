"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppLayout } from "@/components/shared/layout";
import {
  Button,
  Card,
  CardContent,
  CardHeader,
  Input,
  Textarea,
  Select,
  Spinner,
} from "@/components/ui";
import { useAuthStore } from "@/stores/auth";
import { api } from "@/lib/api";
import { ProfileIcon, LinkIcon, BellIcon, LockIcon, PacsIcon, HospitalIcon, PackageIcon } from "@/components/icons";
import { ReactNode } from "react";

const SPECIALTIES = [
  { value: "", label: "— Select Specialty —" },
  { value: "radiology", label: "Radiology" },
  { value: "pathology", label: "Pathology" },
  { value: "ophthalmology", label: "Ophthalmology" },
  { value: "cardiology", label: "Cardiology" },
  { value: "dermatology", label: "Dermatology" },
  { value: "emergency", label: "Emergency Medicine" },
  { value: "nursing", label: "Nursing" },
  { value: "general_practice", label: "General Practice" },
  { value: "administration", label: "Administration" },
  { value: "research", label: "Research" },
  { value: "cross_specialty", label: "Cross-Specialty" },
];

export default function SettingsPage() {
  const router = useRouter();
  const { user, isAuthenticated, isLoading: authLoading, loadUser } = useAuthStore();

  const [fullName, setFullName] = useState("");
  const [bio, setBio] = useState("");
  const [specialty, setSpecialty] = useState("");
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<{ type: "success" | "error"; text: string } | null>(null);
  const [activeSection, setActiveSection] = useState("profile");

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
      return;
    }
    if (user) {
      setFullName(user.full_name || "");
      setBio(user.bio || "");
      setSpecialty(user.specialty || "");
    }
  }, [user, isAuthenticated, authLoading, router]);

  const handleSaveProfile = async () => {
    setSaving(true);
    setMessage(null);
    try {
      await api.updateProfile({
        full_name: fullName,
        bio: bio || null,
        specialty: specialty || null,
      });
      await loadUser();
      setMessage({ type: "success", text: "Profile updated successfully" });
    } catch (err: any) {
      setMessage({ type: "error", text: err.message || "Failed to update profile" });
    } finally {
      setSaving(false);
    }
  };

  if (authLoading || !user) {
    return (
      <AppLayout>
        <div className="flex justify-center py-20">
          <Spinner className="h-8 w-8" />
        </div>
      </AppLayout>
    );
  }

  const SECTIONS: { id: string; label: string; Icon: React.FC<{ size?: number; className?: string }> }[] = [
    { id: "profile", label: "Profile", Icon: ProfileIcon },
    { id: "integrations", label: "Integrations", Icon: LinkIcon },
    { id: "notifications", label: "Notifications", Icon: BellIcon },
    { id: "security", label: "Security", Icon: LockIcon },
  ];

  return (
    <AppLayout>
      <div className="mb-8">
        <h1 className="font-heading text-2xl font-bold text-gray-900">Settings</h1>
        <p className="text-sm text-gray-500 mt-1">
          Manage your account and preferences
        </p>
      </div>

      <div className="flex gap-8">
        {/* Sidebar */}
        <div className="w-52 shrink-0">
          <nav className="space-y-1">
            {SECTIONS.map((section) => (
              <button
                key={section.id}
                onClick={() => setActiveSection(section.id)}
                className={`w-full flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                  activeSection === section.id
                    ? "bg-primary/10 text-primary"
                    : "text-gray-600 hover:bg-gray-50"
                }`}
              >
                <section.Icon size={16} />
                {section.label}
              </button>
            ))}
          </nav>
        </div>

        {/* Content */}
        <div className="flex-1 max-w-2xl">
          {activeSection === "profile" && (
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <h2 className="font-heading font-semibold text-lg">
                    Profile Information
                  </h2>
                  <p className="text-sm text-gray-500">
                    Update your personal details
                  </p>
                </CardHeader>
                <CardContent className="space-y-4">
                  <Input
                    label="Full Name"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    placeholder="Dr. Jane Doe"
                  />
                  <Input
                    label="Email"
                    value={user.email}
                    disabled
                    className="bg-gray-50"
                  />
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1.5">
                      Role
                    </label>
                    <input
                      value={user.role.replace("_", " ")}
                      disabled
                      className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm bg-gray-50 text-gray-500 capitalize"
                    />
                    <p className="text-xs text-gray-400 mt-1">
                      Role cannot be changed after registration
                    </p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1.5">
                      Specialty
                    </label>
                    <select
                      value={specialty}
                      onChange={(e) => setSpecialty(e.target.value)}
                      className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary"
                    >
                      {SPECIALTIES.map((s) => (
                        <option key={s.value} value={s.value}>
                          {s.label}
                        </option>
                      ))}
                    </select>
                  </div>
                  <Textarea
                    label="Bio"
                    value={bio}
                    onChange={(e) => setBio(e.target.value)}
                    placeholder="Tell others about yourself, your experience, and interests..."
                    rows={4}
                  />

                  {message && (
                    <div
                      className={`rounded-md p-3 text-sm ${
                        message.type === "success"
                          ? "bg-green-50 text-green-700"
                          : "bg-red-50 text-red-700"
                      }`}
                    >
                      {message.text}
                    </div>
                  )}

                  <div className="flex justify-end pt-2">
                    <Button onClick={handleSaveProfile} disabled={saving}>
                      {saving ? "Saving..." : "Save Changes"}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}

          {activeSection === "integrations" && (
            <Card>
              <CardHeader>
                <h2 className="font-heading font-semibold text-lg">
                  Integrations
                </h2>
                <p className="text-sm text-gray-500">
                  Connect ARIA to your clinical infrastructure
                </p>
              </CardHeader>
              <CardContent className="space-y-4">
                {([
                  {
                    name: "PACS / DICOM",
                    description: "Connect to your Picture Archiving system for medical image access",
                    status: "Not Connected",
                    Icon: PacsIcon,
                  },
                  {
                    name: "HL7 FHIR Server",
                    description: "Connect to your EHR for patient data and observations",
                    status: "Not Connected",
                    Icon: HospitalIcon,
                  },
                  {
                    name: "MinIO / Object Storage",
                    description: "Configure file storage for workflow artifacts",
                    status: "Configured",
                    Icon: PackageIcon,
                  },
                ] as { name: string; description: string; status: string; Icon: React.FC<{ size?: number; className?: string }> }[]).map((integration) => (
                  <div
                    key={integration.name}
                    className="flex items-center justify-between p-4 rounded-lg border border-gray-200"
                  >
                    <div className="flex items-center gap-3">
                      <span className="text-2xl text-gray-600"><integration.Icon size={24} /></span>
                      <div>
                        <h3 className="text-sm font-medium text-gray-900">
                          {integration.name}
                        </h3>
                        <p className="text-xs text-gray-500">
                          {integration.description}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      <span
                        className={`text-xs font-medium ${
                          integration.status === "Configured"
                            ? "text-green-600"
                            : "text-gray-400"
                        }`}
                      >
                        {integration.status}
                      </span>
                      <Button size="sm" variant="outline">
                        Configure
                      </Button>
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>
          )}

          {activeSection === "notifications" && (
            <Card>
              <CardHeader>
                <h2 className="font-heading font-semibold text-lg">
                  Notification Preferences
                </h2>
                <p className="text-sm text-gray-500">
                  Choose what you want to be notified about
                </p>
              </CardHeader>
              <CardContent className="space-y-4">
                {[
                  { label: "Workflow execution completed", key: "exec_complete", checked: true },
                  { label: "Workflow execution failed", key: "exec_failed", checked: true },
                  { label: "New review on your workflow", key: "new_review", checked: true },
                  { label: "Someone forked your workflow", key: "forked", checked: false },
                  { label: "Marketplace announcements", key: "announcements", checked: false },
                ].map((pref) => (
                  <label
                    key={pref.key}
                    className="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50 cursor-pointer"
                  >
                    <span className="text-sm text-gray-700">{pref.label}</span>
                    <input
                      type="checkbox"
                      defaultChecked={pref.checked}
                      className="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary"
                    />
                  </label>
                ))}
                <div className="flex justify-end pt-2">
                  <Button variant="outline" size="sm">
                    Save Preferences
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}

          {activeSection === "security" && (
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <h2 className="font-heading font-semibold text-lg">
                    Change Password
                  </h2>
                </CardHeader>
                <CardContent className="space-y-4">
                  <Input
                    label="Current Password"
                    type="password"
                    placeholder="••••••••"
                  />
                  <Input
                    label="New Password"
                    type="password"
                    placeholder="••••••••"
                  />
                  <Input
                    label="Confirm New Password"
                    type="password"
                    placeholder="••••••••"
                  />
                  <div className="flex justify-end pt-2">
                    <Button>Update Password</Button>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <h2 className="font-heading font-semibold text-lg">
                    API Keys
                  </h2>
                  <p className="text-sm text-gray-500">
                    Manage API keys for external integrations
                  </p>
                </CardHeader>
                <CardContent>
                  <div className="rounded-lg border border-dashed border-gray-300 p-6 text-center">
                    <p className="text-sm text-gray-500">
                      No API keys created yet
                    </p>
                    <Button variant="outline" size="sm" className="mt-3">
                      Generate API Key
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </div>
      </div>
    </AppLayout>
  );
}
