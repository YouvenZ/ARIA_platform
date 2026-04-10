import { cn } from "@/lib/utils";

interface AriaLogoProps {
  className?: string;
  size?: number;
  variant?: "full" | "mark" | "wordmark";
  theme?: "light" | "dark" | "white";
}

/** ARIA waveform logo mark — abstract pulse line forming "A" */
export function AriaLogo({
  className,
  size = 36,
  variant = "full",
  theme = "dark",
}: AriaLogoProps) {
  const colors = {
    dark: { primary: "#1A56DB", accent: "#0D9488", text: "#111827" },
    light: { primary: "#1A56DB", accent: "#0D9488", text: "#111827" },
    white: { primary: "#ffffff", accent: "#94D2CC", text: "#ffffff" },
  };

  const c = colors[theme];

  if (variant === "mark") {
    return (
      <svg
        viewBox="0 0 40 40"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        width={size}
        height={size}
        className={className}
        aria-label="ARIA logo"
      >
        <rect width="40" height="40" rx="10" fill={c.primary} />
        {/* Stylized "A" formed by pulse/waveform lines */}
        <path
          d="M20 8L10 30h4l2-5h8l2 5h4L20 8z"
          fill="none"
          stroke="white"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        {/* Heartbeat/pulse waveform through the crossbar */}
        <path
          d="M12 23h3l1.5-3 2 6 2-6 1.5 3h6"
          fill="none"
          stroke={c.accent}
          strokeWidth="1.8"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    );
  }

  if (variant === "wordmark") {
    return (
      <span
        className={cn(
          "font-heading font-bold tracking-tight",
          theme === "white" ? "text-white" : "text-gray-900",
          className
        )}
        style={{ fontSize: size * 0.55 }}
      >
        ARIA
      </span>
    );
  }

  // Full logo (mark + wordmark)
  return (
    <div className={cn("flex items-center gap-2.5", className)}>
      <AriaLogo size={size} variant="mark" theme={theme} />
      <div>
        <span
          className={cn(
            "font-heading font-bold tracking-tight block leading-tight",
            theme === "white" ? "text-white" : "text-gray-900"
          )}
          style={{ fontSize: size * 0.5 }}
        >
          ARIA
        </span>
        <span
          className={cn(
            "block leading-tight",
            theme === "white" ? "text-white/60" : "text-gray-400"
          )}
          style={{ fontSize: size * 0.22 }}
        >
          Healthcare AI Platform
        </span>
      </div>
    </div>
  );
}

/** Standalone SVG logo mark for favicon / public use */
export function AriaLogoSvg() {
  return (
    <svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
      <rect width="40" height="40" rx="10" fill="#1A56DB" />
      <path
        d="M20 8L10 30h4l2-5h8l2 5h4L20 8z"
        fill="none"
        stroke="white"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M12 23h3l1.5-3 2 6 2-6 1.5 3h6"
        fill="none"
        stroke="#0D9488"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
