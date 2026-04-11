"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { AppLayout } from "@/components/shared/layout";
import { Button, Card, CardContent, Badge, Input, Spinner, EmptyState } from "@/components/ui";
import { api } from "@/lib/api";
import {
  SpecialtyIcon,
  StarFilledIcon,
  VerifiedIcon,
  DownloadIcon,
  ExecutionIcon,
} from "@/components/icons";

const CATEGORIES = [
  { value: "", label: "All Specialties" },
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

const SORT_OPTIONS = [
  { value: "popular", label: "Most Popular" },
  { value: "newest", label: "Newest" },
  { value: "rating", label: "Highest Rated" },
];

// Demo marketplace data
const DEMO_LISTINGS = [
  {
    id: "1",
    workflow_id: "1",
    price: 0,
    pricing_model: "free",
    category: "radiology",
    featured: true,
    downloads: 847,
    rating_avg: 4.8,
    rating_count: 32,
    workflow: {
      id: "1",
      name: "Chest X-Ray AI Pre-Screening",
      slug: "chest-xray-ai-pre-screening",
      description: "Automated pre-screening of chest X-rays for pneumonia, nodules, and cardiomegaly. Uses CheXNet for classification, GradCAM for explainability.",
      tags: ["radiology", "chest-xray", "screening", "pneumonia", "AI"],
      category: "radiology",
      star_count: 142,
      execution_count: 384,
      author: { full_name: "Dr. Sarah Chen", role: "clinician", developer_badge: false },
    },
  },
  {
    id: "2",
    workflow_id: "2",
    price: 0,
    pricing_model: "free",
    category: "ophthalmology",
    featured: false,
    downloads: 523,
    rating_avg: 4.6,
    rating_count: 18,
    workflow: {
      id: "2",
      name: "Diabetic Retinopathy Grader",
      slug: "diabetic-retinopathy-grader",
      description: "Grades diabetic retinopathy severity from retinal fundus images using AI classification with GradCAM explainability.",
      tags: ["ophthalmology", "diabetic-retinopathy", "fundus", "screening"],
      category: "ophthalmology",
      star_count: 98,
      execution_count: 210,
      author: { full_name: "Dr. Ravi Patel", role: "clinician", developer_badge: false },
    },
  },
  {
    id: "3",
    workflow_id: "3",
    price: 0,
    pricing_model: "free",
    category: "cross_specialty",
    featured: true,
    downloads: 1200,
    rating_avg: 4.9,
    rating_count: 45,
    workflow: {
      id: "3",
      name: "Clinical Document Summarizer",
      slug: "clinical-document-summarizer",
      description: "Summarizes long clinical notes, discharge summaries, or referral letters into concise briefs using medical LLM.",
      tags: ["NLP", "summarization", "clinical-notes", "LLM"],
      category: "cross_specialty",
      star_count: 176,
      execution_count: 520,
      author: { full_name: "Alex Rodriguez", role: "developer", developer_badge: true },
    },
  },
  {
    id: "4",
    workflow_id: "4",
    price: 0,
    pricing_model: "free",
    category: "nursing",
    featured: false,
    downloads: 634,
    rating_avg: 4.5,
    rating_count: 22,
    workflow: {
      id: "4",
      name: "Triage Severity Scorer",
      slug: "triage-severity-scorer",
      description: "Calculates Emergency Severity Index (ESI) level from patient presentation data including vital signs and symptoms.",
      tags: ["nursing", "triage", "emergency", "ESI"],
      category: "nursing",
      star_count: 67,
      execution_count: 156,
      author: { full_name: "James Williams", role: "nurse", developer_badge: false },
    },
  },
  {
    id: "5",
    workflow_id: "5",
    price: 0,
    pricing_model: "free",
    category: "cardiology",
    featured: false,
    downloads: 412,
    rating_avg: 4.7,
    rating_count: 15,
    workflow: {
      id: "5",
      name: "ECG Anomaly Detector",
      slug: "ecg-anomaly-detector",
      description: "Classifies 12-lead ECG for arrhythmias, ST-segment changes, and conduction abnormalities with explainable AI.",
      tags: ["cardiology", "ECG", "arrhythmia", "anomaly-detection"],
      category: "cardiology",
      star_count: 87,
      execution_count: 156,
      author: { full_name: "Dr. Sarah Chen", role: "clinician", developer_badge: false },
    },
  },
  {
    id: "6",
    workflow_id: "6",
    price: 0,
    pricing_model: "free",
    category: "dermatology",
    featured: false,
    downloads: 298,
    rating_avg: 4.4,
    rating_count: 11,
    workflow: {
      id: "6",
      name: "Skin Lesion Classifier",
      slug: "skin-lesion-classifier",
      description: "Classifies dermoscopic images for melanoma, BCC, SCC, and benign lesions using EfficientNet with GradCAM.",
      tags: ["dermatology", "skin-lesion", "melanoma", "classification"],
      category: "dermatology",
      star_count: 54,
      execution_count: 89,
      author: { full_name: "Alex Rodriguez", role: "developer", developer_badge: true },
    },
  },
];

function StarRating({ rating }: { rating: number }) {
  return (
    <div className="flex items-center gap-1">
      {[1, 2, 3, 4, 5].map((star) => (
        <svg
          key={star}
          className={`h-3.5 w-3.5 ${
            star <= Math.round(rating) ? "text-amber-400" : "text-gray-200"
          }`}
          fill="currentColor"
          viewBox="0 0 20 20"
        >
          <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
        </svg>
      ))}
      <span className="text-xs text-gray-500 ml-1">
        {rating.toFixed(1)}
      </span>
    </div>
  );
}

function ListingCard({ listing }: { listing: any }) {
  const wf = listing.workflow;
  return (
    <Card className="hover:shadow-md transition-all group">
      <CardContent className="p-5">
        {/* Header */}
        <div className="flex items-start justify-between mb-3">
          <div className="flex items-center gap-2">
            <SpecialtyIcon specialty={wf.category} size={20} className="text-primary" />
            <Badge variant="primary" className="text-[10px]">
              {wf.category?.replace("_", " ")}
            </Badge>
          </div>
          {listing.pricing_model === "free" ? (
            <Badge variant="success">Free</Badge>
          ) : (
            <Badge variant="warning">${listing.price}</Badge>
          )}
        </div>

        {/* Title */}
        <h3 className="font-heading font-semibold text-gray-900 group-hover:text-primary transition-colors mb-1">
          {wf.name}
        </h3>
        <p className="text-sm text-gray-500 line-clamp-2 mb-3">
          {wf.description}
        </p>

        {/* Tags */}
        <div className="flex flex-wrap gap-1.5 mb-3">
          {wf.tags?.slice(0, 3).map((tag: string) => (
            <span
              key={tag}
              className="rounded-full bg-gray-100 px-2 py-0.5 text-[10px] text-gray-500"
            >
              {tag}
            </span>
          ))}
        </div>

        {/* Rating */}
        <div className="flex items-center justify-between mb-3">
          <StarRating rating={listing.rating_avg} />
          <span className="text-xs text-gray-400">
            {listing.rating_count} reviews
          </span>
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between pt-3 border-t border-gray-100">
          <div className="flex items-center gap-2">
            <div className="h-6 w-6 rounded-full bg-accent/10 flex items-center justify-center text-accent text-xs font-medium">
              {wf.author?.full_name?.charAt(0) || "?"}
            </div>
            <span className="text-xs text-gray-600">
              {wf.author?.full_name}
              {wf.author?.developer_badge && (
                <VerifiedIcon size={14} className="ml-1 text-primary inline-block" />
              )}
            </span>
          </div>
          <div className="flex items-center gap-3 text-xs text-gray-400">
            <span className="flex items-center gap-1"><DownloadIcon size={12} /> {listing.downloads}</span>
            <span className="flex items-center gap-1"><ExecutionIcon size={12} /> {wf.execution_count}</span>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

export default function MarketplacePage() {
  const searchParams = useSearchParams();
  const urlSearch = searchParams.get("search") || "";
  const [listings, setListings] = useState<any[]>(DEMO_LISTINGS);
  const [loading, setLoading] = useState(false);
  const [search, setSearch] = useState(urlSearch);
  const [category, setCategory] = useState("");
  const [sort, setSort] = useState("popular");

  useEffect(() => {
    const q = searchParams.get("search") || "";
    if (q && q !== search) setSearch(q);
  }, [searchParams]);

  useEffect(() => {
    setLoading(true);
    api
      .browseMarketplace({ category: category || undefined, search: search || undefined, sort })
      .then((resp) => {
        const items = resp?.items || [];
        if (items.length > 0) setListings(items);
        else setListings(DEMO_LISTINGS);
      })
      .catch(() => setListings(DEMO_LISTINGS))
      .finally(() => setLoading(false));
  }, [category, sort]);

  const filteredListings = search
    ? listings.filter(
        (l) =>
          l.workflow?.name?.toLowerCase().includes(search.toLowerCase()) ||
          l.workflow?.description?.toLowerCase().includes(search.toLowerCase())
      )
    : listings;

  const displayListings = category
    ? filteredListings.filter((l) => l.category === category || l.workflow?.category === category)
    : filteredListings;

  return (
    <AppLayout>
      {/* Hero Banner */}
      <div className="rounded-xl bg-gradient-to-r from-accent to-teal-700 p-8 mb-8 text-white">
        <h1 className="font-heading text-3xl font-bold">Workflow Marketplace</h1>
        <p className="mt-2 text-teal-100 max-w-xl">
          Discover, share, and deploy AI-powered healthcare workflows.
          Built by the community, for the community.
        </p>
        <div className="mt-6 relative max-w-lg">
          <svg
            className="absolute left-4 top-1/2 h-5 w-5 -translate-y-1/2 text-gray-400"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
            />
          </svg>
          <input
            type="text"
            placeholder="Search workflows..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-lg border-0 bg-white/20 py-3 pl-12 pr-4 text-white placeholder:text-teal-200 focus:bg-white/30 focus:outline-none focus:ring-2 focus:ring-white/40 backdrop-blur"
          />
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex gap-2 flex-wrap">
          {CATEGORIES.map((cat) => (
            <button
              key={cat.value}
              onClick={() => setCategory(cat.value)}
              className={`rounded-full px-3 py-1.5 text-xs font-medium transition-colors ${
                category === cat.value
                  ? "bg-primary text-white"
                  : "bg-gray-100 text-gray-600 hover:bg-gray-200"
              }`}
            >
              {cat.value ? <SpecialtyIcon specialty={cat.value} size={14} className="inline mr-1" /> : null}
              {cat.label}
            </button>
          ))}
        </div>
        <select
          value={sort}
          onChange={(e) => setSort(e.target.value)}
          className="rounded-md border border-gray-300 px-3 py-1.5 text-sm"
        >
          {SORT_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      </div>

      {/* Grid */}
      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner className="h-8 w-8" />
        </div>
      ) : displayListings.length === 0 ? (
        <EmptyState
          title="No workflows found"
          description="Try adjusting your search or filters"
        />
      ) : (
        <div className="grid grid-cols-3 gap-6">
          {displayListings.map((listing) => (
            <Link
              key={listing.id}
              href={`/workflows/${listing.workflow_id || listing.workflow?.id}`}
            >
              <ListingCard listing={listing} />
            </Link>
          ))}
        </div>
      )}
    </AppLayout>
  );
}
