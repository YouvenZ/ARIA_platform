import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(date: string | Date): string {
  return new Date(date).toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export function timeAgo(date: string | Date): string {
  const seconds = Math.floor(
    (new Date().getTime() - new Date(date).getTime()) / 1000
  );
  const intervals = [
    { label: "year", seconds: 31536000 },
    { label: "month", seconds: 2592000 },
    { label: "week", seconds: 604800 },
    { label: "day", seconds: 86400 },
    { label: "hour", seconds: 3600 },
    { label: "minute", seconds: 60 },
  ];
  for (const interval of intervals) {
    const count = Math.floor(seconds / interval.seconds);
    if (count > 0) return `${count} ${interval.label}${count > 1 ? "s" : ""} ago`;
  }
  return "just now";
}

// Map node types to colors
export const NODE_TYPE_COLORS: Record<string, string> = {
  python: "#3B82F6",
  javascript: "#F59E0B",
  pytorch_model: "#EF4444",
  sklearn_model: "#F97316",
  llm: "#8B5CF6",
  captum: "#EC4899",
  api_call: "#6366F1",
  dicom_op: "#0D9488",
  hl7_fhir: "#14B8A6",
  rule_engine: "#F59E0B",
  notification: "#22C55E",
  human_review: "#1A56DB",
  data_transform: "#64748B",
  docker: "#2563EB",
  command: "#475569",
};

export const SPECIALTY_ICONS: Record<string, string> = {
  radiology: "🔬",
  pathology: "🔬",
  ophthalmology: "👁️",
  cardiology: "❤️",
  dermatology: "🖐️",
  emergency: "🚨",
  general_practice: "🩺",
  nursing: "💊",
  administration: "📋",
  research: "🧪",
  cross_specialty: "🔗",
};
