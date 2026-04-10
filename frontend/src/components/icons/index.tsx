import { cn } from "@/lib/utils";

interface IconProps {
  className?: string;
  size?: number;
}

const defaultProps = { size: 20 };

function makeIcon(
  paths: React.ReactNode,
  name: string,
  viewBox = "0 0 24 24"
) {
  const Icon = ({ className, size = defaultProps.size }: IconProps) => (
    <svg
      viewBox={viewBox}
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      width={size}
      height={size}
      className={cn("shrink-0", className)}
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {paths}
    </svg>
  );
  Icon.displayName = name;
  return Icon;
}

// ─── Navigation Icons ──────────────────────────────────────

export const DashboardIcon = makeIcon(
  <>
    <rect x="3" y="3" width="7" height="7" rx="1.5" />
    <rect x="14" y="3" width="7" height="4" rx="1.5" />
    <rect x="14" y="11" width="7" height="10" rx="1.5" />
    <rect x="3" y="14" width="7" height="7" rx="1.5" />
  </>,
  "DashboardIcon"
);

export const WorkflowIcon = makeIcon(
  <>
    <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z" />
  </>,
  "WorkflowIcon"
);

export const MarketplaceIcon = makeIcon(
  <>
    <path d="M3 9l1.5-5.5A1 1 0 015.46 3h13.08a1 1 0 01.96.7L21 9" />
    <path d="M3 9h18v11a1 1 0 01-1 1H4a1 1 0 01-1-1V9z" />
    <path d="M9 21V13h6v8" />
  </>,
  "MarketplaceIcon"
);

export const ExecutionIcon = makeIcon(
  <>
    <circle cx="12" cy="12" r="9" />
    <polygon points="10,8 16,12 10,16" fill="currentColor" stroke="none" />
  </>,
  "ExecutionIcon"
);

export const ProfileIcon = makeIcon(
  <>
    <circle cx="12" cy="8" r="4" />
    <path d="M20 21a8 8 0 00-16 0" />
  </>,
  "ProfileIcon"
);

export const SettingsIcon = makeIcon(
  <>
    <circle cx="12" cy="12" r="3" />
    <path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 01-2.83 2.83l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 012.83-2.83l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 014 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z" />
  </>,
  "SettingsIcon"
);

// ─── Specialty / Medical Icons ─────────────────────────────

export const RadiologyIcon = makeIcon(
  <>
    <circle cx="12" cy="12" r="9" />
    <path d="M12 3v18" />
    <path d="M3 12h18" />
    <circle cx="12" cy="12" r="4" strokeDasharray="2 2" />
  </>,
  "RadiologyIcon"
);

export const PathologyIcon = makeIcon(
  <>
    <path d="M14.5 2v6.5a2.5 2.5 0 005 0V2" />
    <path d="M18 8.5a6 6 0 01-12 0" />
    <line x1="12" y1="14" x2="12" y2="22" />
    <line x1="9" y1="22" x2="15" y2="22" />
  </>,
  "PathologyIcon"
);

export const OphthalmologyIcon = makeIcon(
  <>
    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8S1 12 1 12z" />
    <circle cx="12" cy="12" r="3" />
  </>,
  "OphthalmologyIcon"
);

export const CardiologyIcon = makeIcon(
  <>
    <path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z" />
  </>,
  "CardiologyIcon"
);

export const DermatologyIcon = makeIcon(
  <>
    <path d="M12 22c5.523 0 10-4.477 10-10S17.523 2 12 2" />
    <path d="M12 22C6.477 22 2 17.523 2 12S6.477 2 12 2" />
    <path d="M8 9a2 2 0 114 0 2 2 0 01-4 0z" />
    <path d="M14 15a1.5 1.5 0 113 0 1.5 1.5 0 01-3 0z" />
    <path d="M7 15a1 1 0 112 0 1 1 0 01-2 0z" />
  </>,
  "DermatologyIcon"
);

export const EmergencyIcon = makeIcon(
  <>
    <path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" />
    <line x1="12" y1="9" x2="12" y2="13" />
    <line x1="12" y1="17" x2="12.01" y2="17" />
  </>,
  "EmergencyIcon"
);

export const StethoscopeIcon = makeIcon(
  <>
    <path d="M4.8 2.3A.3.3 0 105 2H4a2 2 0 00-2 2v5a6 6 0 0012 0V4a2 2 0 00-2-2h-1a.2.2 0 10.3.3" />
    <path d="M8 15v1a6 6 0 006 6 6 6 0 006-6v-4" />
    <circle cx="20" cy="10" r="2" />
  </>,
  "StethoscopeIcon"
);

export const NursingIcon = makeIcon(
  <>
    <path d="M10.5 1.5H8.25A2.25 2.25 0 006 3.75v.75a.75.75 0 00.75.75h10.5a.75.75 0 00.75-.75v-.75a2.25 2.25 0 00-2.25-2.25H13.5" />
    <rect x="4.5" y="5.25" width="15" height="16.5" rx="2" />
    <line x1="12" y1="10" x2="12" y2="16" />
    <line x1="9" y1="13" x2="15" y2="13" />
  </>,
  "NursingIcon"
);

export const AdminIcon = makeIcon(
  <>
    <rect x="3" y="3" width="18" height="18" rx="2" />
    <line x1="7" y1="8" x2="17" y2="8" />
    <line x1="7" y1="12" x2="17" y2="12" />
    <line x1="7" y1="16" x2="13" y2="16" />
  </>,
  "AdminIcon"
);

export const ResearchIcon = makeIcon(
  <>
    <path d="M9 3v7.4a2 2 0 01-.6 1.4L5 15.2a2 2 0 00-.6 1.4V19a2 2 0 002 2h11.2a2 2 0 002-2v-2.4a2 2 0 00-.6-1.4l-3.4-3.4a2 2 0 01-.6-1.4V3" />
    <path d="M8 3h8" />
    <path d="M7 17c.7-.7 3-1 5-1s4.3.3 5 1" />
  </>,
  "ResearchIcon"
);

export const CrossSpecialtyIcon = makeIcon(
  <>
    <circle cx="12" cy="12" r="9" />
    <line x1="12" y1="8" x2="12" y2="16" />
    <line x1="8" y1="12" x2="16" y2="12" />
  </>,
  "CrossSpecialtyIcon"
);

// ─── Action / Feature Icons ───────────────────────────────

export const StarIcon = makeIcon(
  <>
    <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
  </>,
  "StarIcon"
);

export const StarFilledIcon = makeIcon(
  <>
    <polygon
      points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"
      fill="currentColor"
    />
  </>,
  "StarFilledIcon"
);

export const ForkIcon = makeIcon(
  <>
    <circle cx="12" cy="18" r="3" />
    <circle cx="6" cy="6" r="3" />
    <circle cx="18" cy="6" r="3" />
    <path d="M18 9v1a2 2 0 01-2 2H8a2 2 0 01-2-2V9" />
    <line x1="12" y1="12" x2="12" y2="15" />
  </>,
  "ForkIcon"
);

export const DownloadIcon = makeIcon(
  <>
    <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
    <polyline points="7 10 12 15 17 10" />
    <line x1="12" y1="15" x2="12" y2="3" />
  </>,
  "DownloadIcon"
);

export const ShareIcon = makeIcon(
  <>
    <circle cx="18" cy="5" r="3" />
    <circle cx="6" cy="12" r="3" />
    <circle cx="18" cy="19" r="3" />
    <line x1="8.59" y1="13.51" x2="15.42" y2="17.49" />
    <line x1="15.41" y1="6.51" x2="8.59" y2="10.49" />
  </>,
  "ShareIcon"
);

export const AutomateIcon = makeIcon(
  <>
    <polyline points="23 4 23 10 17 10" />
    <polyline points="1 20 1 14 7 14" />
    <path d="M3.51 9a9 9 0 0114.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0020.49 15" />
  </>,
  "AutomateIcon"
);

export const BuildIcon = makeIcon(
  <>
    <rect x="2" y="6" width="6" height="6" rx="1" />
    <rect x="16" y="6" width="6" height="6" rx="1" />
    <rect x="9" y="14" width="6" height="6" rx="1" />
    <path d="M8 9h8" />
    <path d="M12 12v2" />
  </>,
  "BuildIcon"
);

export const PublishIcon = makeIcon(
  <>
    <path d="M4 12v8a2 2 0 002 2h12a2 2 0 002-2v-8" />
    <polyline points="16 6 12 2 8 6" />
    <line x1="12" y1="2" x2="12" y2="15" />
  </>,
  "PublishIcon"
);

// ─── Status Icons ─────────────────────────────────────────

export const CheckCircleIcon = makeIcon(
  <>
    <path d="M22 11.08V12a10 10 0 11-5.93-9.14" />
    <polyline points="22 4 12 14.01 9 11.01" />
  </>,
  "CheckCircleIcon"
);

export const XCircleIcon = makeIcon(
  <>
    <circle cx="12" cy="12" r="10" />
    <line x1="15" y1="9" x2="9" y2="15" />
    <line x1="9" y1="9" x2="15" y2="15" />
  </>,
  "XCircleIcon"
);

export const RefreshIcon = makeIcon(
  <>
    <polyline points="23 4 23 10 17 10" />
    <path d="M20.49 15a9 9 0 11-2.12-9.36L23 10" />
  </>,
  "RefreshIcon"
);

export const ClockIcon = makeIcon(
  <>
    <circle cx="12" cy="12" r="10" />
    <polyline points="12 6 12 12 16 14" />
  </>,
  "ClockIcon"
);

export const BanIcon = makeIcon(
  <>
    <circle cx="12" cy="12" r="10" />
    <line x1="4.93" y1="4.93" x2="19.07" y2="19.07" />
  </>,
  "BanIcon"
);

// ─── UI / Misc Icons ──────────────────────────────────────

export const CheckIcon = makeIcon(
  <>
    <polyline points="20 6 9 17 4 12" />
  </>,
  "CheckIcon"
);

export const XIcon = makeIcon(
  <>
    <line x1="18" y1="6" x2="6" y2="18" />
    <line x1="6" y1="6" x2="18" y2="18" />
  </>,
  "XIcon"
);

export const InfoIcon = makeIcon(
  <>
    <circle cx="12" cy="12" r="10" />
    <line x1="12" y1="16" x2="12" y2="12" />
    <line x1="12" y1="8" x2="12.01" y2="8" />
  </>,
  "InfoIcon"
);

export const AlertTriangleIcon = makeIcon(
  <>
    <path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" />
    <line x1="12" y1="9" x2="12" y2="13" />
    <line x1="12" y1="17" x2="12.01" y2="17" />
  </>,
  "AlertTriangleIcon"
);

export const BellIcon = makeIcon(
  <>
    <path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9" />
    <path d="M13.73 21a2 2 0 01-3.46 0" />
  </>,
  "BellIcon"
);

export const LockIcon = makeIcon(
  <>
    <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
    <path d="M7 11V7a5 5 0 0110 0v4" />
  </>,
  "LockIcon"
);

export const LinkIcon = makeIcon(
  <>
    <path d="M10 13a5 5 0 007.54.54l3-3a5 5 0 00-7.07-7.07l-1.72 1.71" />
    <path d="M14 11a5 5 0 00-7.54-.54l-3 3a5 5 0 007.07 7.07l1.71-1.71" />
  </>,
  "LinkIcon"
);

export const SearchIcon = makeIcon(
  <>
    <circle cx="11" cy="11" r="8" />
    <line x1="21" y1="21" x2="16.65" y2="16.65" />
  </>,
  "SearchIcon"
);

export const VerifiedIcon = makeIcon(
  <>
    <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" fill="currentColor" />
    <polyline points="9 12 11 14 15 10" stroke="white" strokeWidth="2" fill="none" />
  </>,
  "VerifiedIcon"
);

export const PacsIcon = makeIcon(
  <>
    <rect x="2" y="3" width="20" height="14" rx="2" />
    <circle cx="12" cy="10" r="4" strokeDasharray="2 2" />
    <line x1="8" y1="21" x2="16" y2="21" />
    <line x1="12" y1="17" x2="12" y2="21" />
  </>,
  "PacsIcon"
);

export const HospitalIcon = makeIcon(
  <>
    <rect x="3" y="3" width="18" height="18" rx="2" />
    <line x1="12" y1="8" x2="12" y2="16" />
    <line x1="8" y1="12" x2="16" y2="12" />
  </>,
  "HospitalIcon"
);

export const PackageIcon = makeIcon(
  <>
    <line x1="16.5" y1="9.4" x2="7.5" y2="4.21" />
    <path d="M21 16V8a2 2 0 00-1-1.73l-7-4a2 2 0 00-2 0l-7 4A2 2 0 003 8v8a2 2 0 001 1.73l7 4a2 2 0 002 0l7-4A2 2 0 0021 16z" />
    <polyline points="3.27 6.96 12 12.01 20.73 6.96" />
    <line x1="12" y1="22.08" x2="12" y2="12" />
  </>,
  "PackageIcon"
);

// ─── Specialty Icon Map (JSX elements) ───────────────────

export const SPECIALTY_ICON_COMPONENTS: Record<string, React.FC<IconProps>> = {
  radiology: RadiologyIcon,
  pathology: PathologyIcon,
  ophthalmology: OphthalmologyIcon,
  cardiology: CardiologyIcon,
  dermatology: DermatologyIcon,
  emergency: EmergencyIcon,
  general_practice: StethoscopeIcon,
  nursing: NursingIcon,
  administration: AdminIcon,
  research: ResearchIcon,
  cross_specialty: CrossSpecialtyIcon,
};

/** Render a specialty icon by key, with fallback */
export function SpecialtyIcon({
  specialty,
  className,
  size = 20,
}: {
  specialty: string;
  className?: string;
  size?: number;
}) {
  const IconComp = SPECIALTY_ICON_COMPONENTS[specialty] || CrossSpecialtyIcon;
  return <IconComp className={className} size={size} />;
}
