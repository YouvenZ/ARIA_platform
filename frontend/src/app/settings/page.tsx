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

const LLM_PROVIDERS = [
  { value: "anthropic", label: "Anthropic (Claude)", models: ["claude-3-5-haiku-20241022", "claude-3-5-sonnet-20241022", "claude-3-opus-20240229"] },
  { value: "openai", label: "OpenAI (GPT)", models: ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo"] },
  { value: "ollama", label: "Ollama (Local / Keyless)", models: ["llama3.1", "mistral", "gemma2"] },
  { value: "groq", label: "Groq (Fast Inference)", models: ["llama-3.1-70b-versatile", "mixtral-8x7b-32768"] },
  { value: "together", label: "Together AI", models: ["meta-llama/Llama-3-70b-chat-hf", "mistralai/Mixtral-8x7B-Instruct-v0.1"] },
  { value: "gemini", label: "Google Gemini", models: ["gemini/gemini-1.5-flash", "gemini/gemini-1.5-pro"] },
  { value: "azure", label: "Azure OpenAI", models: ["azure/gpt-4o", "azure/gpt-4o-mini"] },
];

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

  // LLM provider settings (stored in localStorage — frontend preference only)
  const [llmProvider, setLlmProvider] = useState("anthropic");
  const [llmModel, setLlmModel] = useState("");
  const [llmApiKey, setLlmApiKey] = useState("");
  const [llmBaseUrl, setLlmBaseUrl] = useState("");
  const [llmSaved, setLlmSaved] = useState(false);

  useEffect(() => {
    // Load saved LLM prefs from localStorage
    if (typeof window !== "undefined") {
      setLlmProvider(localStorage.getItem("aria_llm_provider") || "anthropic");
      setLlmModel(localStorage.getItem("aria_llm_model") || "");
      setLlmApiKey(localStorage.getItem("aria_llm_api_key") || "");
      setLlmBaseUrl(localStorage.getItem("aria_llm_base_url") || "");
    }
  }, []);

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

  const handleSaveLlm = () => {
    if (typeof window !== "undefined") {
      localStorage.setItem("aria_llm_provider", llmProvider);
      localStorage.setItem("aria_llm_model", llmModel);
      localStorage.setItem("aria_llm_api_key", llmApiKey);
      localStorage.setItem("aria_llm_base_url", llmBaseUrl);
    }
    setLlmSaved(true);
    setTimeout(() => setLlmSaved(false), 2500);
  };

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
    { id: "ai_provider", label: "AI Provider", Icon: PackageIcon },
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

          {activeSection === "ai_provider" && (
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <h2 className="font-heading font-semibold text-lg">AI / LLM Provider</h2>
                  <p className="text-sm text-gray-500">
                    Configure which LLM provider powers ARIA&apos;s AI nodes. Settings are stored locally in your browser and used for demo purposes.
                  </p>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1.5">Provider</label>
                    <select
                      value={llmProvider}
                      onChange={(e) => { setLlmProvider(e.target.value); setLlmModel(""); }}
                      className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary"
                    >
                      {LLM_PROVIDERS.map((p) => (
                        <option key={p.value} value={p.value}>{p.label}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1.5">Model <span className="text-gray-400 font-normal">(leave blank for provider default)</span></label>
                    <select
                      value={llmModel}
                      onChange={(e) => setLlmModel(e.target.value)}
                      className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary"
                    >
                      <option value="">— Provider Default —</option>
                      {(LLM_PROVIDERS.find((p) => p.value === llmProvider)?.models || []).map((m) => (
                        <option key={m} value={m}>{m}</option>
                      ))}
                    </select>
                  </div>
                  {llmProvider !== "ollama" && (
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1.5">API Key</label>
                      <input
                        type="password"
                        value={llmApiKey}
                        onChange={(e) => setLlmApiKey(e.target.value)}
                        placeholder={`${llmProvider.toUpperCase()}_API_KEY`}
                        className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary"
                      />
                      <p className="text-xs text-gray-400 mt-1">Stored only in your browser. Never sent to ARIA servers.</p>
                    </div>
                  )}
                  {(llmProvider === "ollama" || llmProvider === "azure") && (
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1.5">Base URL</label>
                      <input
                        type="text"
                        value={llmBaseUrl}
                        onChange={(e) => setLlmBaseUrl(e.target.value)}
                        placeholder={llmProvider === "ollama" ? "http://localhost:11434" : "https://your-resource.openai.azure.com/"}
                        className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary"
                      />
                    </div>
                  )}

                  <div className="rounded-lg bg-blue-50 border border-blue-100 p-3 text-xs text-blue-700">
                    <p className="font-medium mb-1">Runtime Configuration</p>
                    <p>To apply these settings to the backend, set the following environment variables in your <code className="bg-blue-100 px-1 rounded">.env</code> or <code className="bg-blue-100 px-1 rounded">docker-compose.yml</code>:</p>
                    <pre className="mt-2 font-mono bg-blue-100 rounded p-2 text-[10px] leading-relaxed overflow-x-auto">
{`LLM_PROVIDER=${llmProvider}
${llmModel ? `LLM_MODEL=${llmModel}\n` : ""}${llmProvider === "anthropic" ? "ANTHROPIC_API_KEY=<your-key>" : ""}${llmProvider === "openai" ? "OPENAI_API_KEY=<your-key>" : ""}${llmProvider === "groq" ? "GROQ_API_KEY=<your-key>" : ""}${llmProvider === "together" ? "TOGETHER_API_KEY=<your-key>" : ""}${llmProvider === "gemini" ? "GEMINI_API_KEY=<your-key>" : ""}${llmProvider === "ollama" ? `LLM_BASE_URL=${llmBaseUrl || "http://localhost:11434"}` : ""}${llmProvider === "azure" ? `LLM_API_KEY=<your-azure-key>\nLLM_BASE_URL=${llmBaseUrl || "https://your-resource.openai.azure.com/"}` : ""}`}
                    </pre>
                  </div>

                  {llmSaved && (
                    <div className="rounded-md p-3 text-sm bg-green-50 text-green-700">
                      Provider preferences saved to browser storage.
                    </div>
                  )}
                  <div className="flex justify-end pt-2">
                    <Button onClick={handleSaveLlm}>Save Provider Settings</Button>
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
