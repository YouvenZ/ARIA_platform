import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ARIA — Healthcare AI Workflow Platform",
  description:
    "Augmented Real-time Intelligent Assistant for Healthcare. Build, share, and automate AI-powered clinical workflows.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  );
}
