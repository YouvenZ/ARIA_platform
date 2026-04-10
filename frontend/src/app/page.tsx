"use client";

import Link from "next/link";
import { Button, Badge } from "@/components/ui";
import { AriaLogo } from "@/components/icons/aria-logo";
import {
  RadiologyIcon,
  PathologyIcon,
  OphthalmologyIcon,
  CardiologyIcon,
  EmergencyIcon,
  NursingIcon,
  BuildIcon,
  ShareIcon,
  AutomateIcon,
} from "@/components/icons";

const SPECIALTIES = [
  { name: "Radiology", Icon: RadiologyIcon, workflows: 12, desc: "AI-assisted imaging analysis" },
  { name: "Pathology", Icon: PathologyIcon, workflows: 8, desc: "Digital slide analysis pipelines" },
  { name: "Ophthalmology", Icon: OphthalmologyIcon, workflows: 6, desc: "Retinal screening & OCT analysis" },
  { name: "Cardiology", Icon: CardiologyIcon, workflows: 7, desc: "ECG & echo interpretation" },
  { name: "Emergency", Icon: EmergencyIcon, workflows: 5, desc: "Triage & early warning systems" },
  { name: "Nursing", Icon: NursingIcon, workflows: 6, desc: "Care workflows & assessments" },
];

const FEATURES = [
  {
    title: "Build",
    desc: "Create AI workflows visually or describe them in plain text. No coding required.",
    Icon: BuildIcon,
  },
  {
    title: "Share",
    desc: "Publish to the marketplace. Collaborate with peers. Fork and customize.",
    Icon: ShareIcon,
  },
  {
    title: "Automate",
    desc: "Schedule workflows, trigger on events, integrate with PACS & EHR systems.",
    Icon: AutomateIcon,
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="border-b border-gray-100 bg-white/95 backdrop-blur sticky top-0 z-50">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-6">
          <div className="flex items-center gap-3">
            <AriaLogo size={32} variant="mark" />
            <span className="font-heading font-bold text-xl text-gray-900">ARIA</span>
          </div>
          <div className="flex items-center gap-6">
            <Link href="/marketplace" className="text-sm text-gray-600 hover:text-gray-900">
              Marketplace
            </Link>
            <Link href="/login" className="text-sm text-gray-600 hover:text-gray-900">
              Sign In
            </Link>
            <Link href="/register">
              <Button size="sm">Get Started</Button>
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="relative overflow-hidden bg-gradient-to-b from-blue-50/50 to-white py-24">
        <div className="mx-auto max-w-7xl px-6 text-center">
          <Badge variant="primary" className="mb-4 text-sm px-4 py-1">
            Healthcare AI Platform
          </Badge>
          <h1 className="font-heading text-5xl font-bold tracking-tight text-gray-900 sm:text-6xl">
            Forging the future of healthcare,
            <br />
            <span className="text-primary">one workflow at a time.</span>
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-gray-600">
            ARIA empowers healthcare professionals to create, discover, share, and automate
            AI-powered workflows — from radiology pre-screening to clinical document
            summarization.
          </p>
          <div className="mt-10 flex items-center justify-center gap-4">
            <Link href="/register">
              <Button size="lg">Start Building — Free</Button>
            </Link>
            <Link href="/marketplace">
              <Button variant="outline" size="lg">Explore Marketplace</Button>
            </Link>
          </div>

          {/* Stats */}
          <div className="mt-16 grid grid-cols-4 gap-8 max-w-3xl mx-auto">
            {[
              { value: "50+", label: "Workflow Templates" },
              { value: "10+", label: "Specialties" },
              { value: "6", label: "Medical Standards" },
              { value: "100%", label: "Human-in-the-Loop" },
            ].map((stat) => (
              <div key={stat.label}>
                <div className="text-3xl font-bold text-primary font-heading">{stat.value}</div>
                <div className="text-sm text-gray-500 mt-1">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Value Proposition */}
      <section className="py-20 bg-white">
        <div className="mx-auto max-w-7xl px-6">
          <div className="text-center mb-12">
            <h2 className="font-heading text-3xl font-bold text-gray-900">
              Build. Share. Heal.
            </h2>
            <p className="mt-3 text-gray-600">
              Everything you need to bring AI into your clinical practice.
            </p>
          </div>
          <div className="grid grid-cols-3 gap-8">
            {FEATURES.map((feature) => (
              <div
                key={feature.title}
                className="rounded-xl border border-gray-200 p-8 text-center hover:shadow-lg transition-shadow"
              >
                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-xl bg-primary/10 text-primary mb-5">
                  <feature.Icon size={28} />
                </div>
                <h3 className="font-heading text-xl font-semibold text-gray-900">
                  {feature.title}
                </h3>
                <p className="mt-2 text-sm text-gray-600">{feature.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Specialties */}
      <section className="py-20 bg-gray-50">
        <div className="mx-auto max-w-7xl px-6">
          <div className="text-center mb-12">
            <h2 className="font-heading text-3xl font-bold text-gray-900">
              Workflows for Every Specialty
            </h2>
            <p className="mt-3 text-gray-600">
              Purpose-built AI pipelines for your clinical domain.
            </p>
          </div>
          <div className="grid grid-cols-3 gap-6">
            {SPECIALTIES.map((spec) => (
              <div
                key={spec.name}
                className="flex items-start gap-4 rounded-xl bg-white border border-gray-200 p-6 hover:shadow-md transition-shadow"
              >
                <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-primary/10 text-primary shrink-0">
                  <spec.Icon size={22} />
                </div>
                <div>
                  <h3 className="font-heading font-semibold text-gray-900">{spec.name}</h3>
                  <p className="text-sm text-gray-500 mt-1">{spec.desc}</p>
                  <p className="text-xs text-primary mt-2 font-medium">
                    {spec.workflows} workflows available
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 bg-white">
        <div className="mx-auto max-w-7xl px-6">
          <div className="text-center mb-12">
            <h2 className="font-heading text-3xl font-bold text-gray-900">How It Works</h2>
          </div>
          <div className="grid grid-cols-4 gap-8">
            {[
              { step: "1", title: "Sign Up", desc: "Choose your role & specialty" },
              { step: "2", title: "Build or Browse", desc: "Create workflows or discover existing ones" },
              { step: "3", title: "Connect", desc: "Link to your PACS, EHR, and clinical systems" },
              { step: "4", title: "Automate", desc: "Run on-demand or schedule automated execution" },
            ].map((item) => (
              <div key={item.step} className="text-center">
                <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-primary text-white font-heading font-bold text-lg mb-4">
                  {item.step}
                </div>
                <h3 className="font-heading font-semibold text-gray-900">{item.title}</h3>
                <p className="mt-1 text-sm text-gray-500">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 bg-primary">
        <div className="mx-auto max-w-3xl px-6 text-center">
          <h2 className="font-heading text-3xl font-bold text-white">
            Ready to transform your clinical workflow?
          </h2>
          <p className="mt-4 text-blue-100">
            Join healthcare professionals worldwide who are using ARIA to bring AI
            into their daily practice.
          </p>
          <Link href="/register">
            <Button variant="secondary" size="lg" className="mt-8 bg-white text-primary hover:bg-gray-100">
              Get Started for Free
            </Button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-gray-200 bg-white py-12">
        <div className="mx-auto max-w-7xl px-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <AriaLogo size={28} variant="mark" />
              <span className="font-heading font-semibold text-gray-900">ARIA</span>
            </div>
            <p className="text-sm text-gray-500">
              © 2026 ARIA Healthcare. Built for HSIL Hackathon.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
