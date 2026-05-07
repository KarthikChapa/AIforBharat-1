"use client";

import Link from "next/link";
import { useState } from "react";
import { LoginModal } from "@/components/login-modal";

export default function PublicLanding() {
  const [showLogin, setShowLogin] = useState(false);

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="border-b border-gray-100 bg-white/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">TQ</span>
            </div>
            <span className="font-semibold text-gray-900 text-lg">TenderIQ</span>
          </div>

          <nav className="hidden md:flex items-center gap-8">
            <Link href="/tenders" className="text-sm text-gray-600 hover:text-gray-900 transition">
              Tenders
            </Link>
            <Link href="/awards" className="text-sm text-gray-600 hover:text-gray-900 transition">
              Awards
            </Link>
            <Link href="/dashboard" className="text-sm text-gray-600 hover:text-gray-900 transition">
              Dashboard
            </Link>
            <Link href="/about" className="text-sm text-gray-600 hover:text-gray-900 transition">
              About
            </Link>
          </nav>

          <button
            onClick={() => setShowLogin(true)}
            className="px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 transition shadow-sm"
          >
            Sign In
          </button>
        </div>
      </header>

      {/* Hero Section */}
      <section className="max-w-7xl mx-auto px-6 pt-20 pb-16">
        <div className="text-center max-w-3xl mx-auto">
          <div className="inline-flex items-center gap-2 px-3 py-1 bg-indigo-50 text-indigo-700 rounded-full text-xs font-medium mb-6">
            <span className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-pulse" />
            AI-Powered Government Procurement
          </div>

          <h1 className="text-4xl md:text-5xl font-bold text-gray-900 tracking-tight leading-tight">
            Transparent, Fair, and
            <br />
            <span className="text-indigo-600">Explainable</span> Tender Evaluation
          </h1>

          <p className="mt-6 text-lg text-gray-600 leading-relaxed">
            TenderIQ automates eligibility analysis for government procurement.
            Every decision is traceable, every verdict is explainable, and no
            bidder is silently disqualified.
          </p>

          <div className="mt-10 flex items-center justify-center gap-4">
            <Link
              href="/tenders"
              className="px-6 py-3 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 transition shadow-sm"
            >
              View Active Tenders
            </Link>
            <Link
              href="/about"
              className="px-6 py-3 bg-white text-gray-700 font-medium rounded-lg border border-gray-200 hover:border-gray-300 transition"
            >
              How It Works
            </Link>
          </div>
        </div>
      </section>

      {/* Stats Bar */}
      <section className="border-y border-gray-100 bg-gray-50/50">
        <div className="max-w-7xl mx-auto px-6 py-8 grid grid-cols-2 md:grid-cols-4 gap-8">
          {[
            { label: "Tenders Processed", value: "12" },
            { label: "Bidders Evaluated", value: "47" },
            { label: "Avg Processing Time", value: "2.5 hrs" },
            { label: "Faster Than Manual", value: "85%" },
          ].map((stat) => (
            <div key={stat.label} className="text-center">
              <div className="text-2xl font-bold text-gray-900">{stat.value}</div>
              <div className="text-sm text-gray-500 mt-1">{stat.label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section className="max-w-7xl mx-auto px-6 py-20">
        <h2 className="text-2xl font-bold text-gray-900 text-center mb-12">
          How It Works
        </h2>

        <div className="grid md:grid-cols-4 gap-8">
          {[
            {
              step: "01",
              title: "Upload Tender",
              desc: "Upload the tender document. AI extracts eligibility criteria automatically.",
              icon: (
                <svg width={28} height={28} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="text-indigo-500">
                  <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" strokeLinecap="round" strokeLinejoin="round" />
                  <polyline points="14,2 14,8 20,8" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              ),
            },
            {
              step: "02",
              title: "Submit Bids",
              desc: "Bidders upload documents in any format — PDFs, scans, photos, Word files.",
              icon: (
                <svg width={28} height={28} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="text-indigo-500">
                  <polyline points="16,16 12,12 8,16" strokeLinecap="round" strokeLinejoin="round" />
                  <line x1="12" y1="12" x2="12" y2="21" strokeLinecap="round" strokeLinejoin="round" />
                  <path d="M20.39 18.39A5 5 0 0018 9h-1.26A8 8 0 103 16.3" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              ),
            },
            {
              step: "03",
              title: "AI Evaluates",
              desc: "Hybrid AI (ML models + rules + LLM) evaluates each bidder against each criterion.",
              icon: (
                <svg width={28} height={28} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="text-indigo-500">
                  <circle cx="12" cy="12" r="3" strokeLinecap="round" strokeLinejoin="round" />
                  <path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              ),
            },
            {
              step: "04",
              title: "Explainable Results",
              desc: "Every verdict comes with an explanation, source reference, and confidence score.",
              icon: (
                <svg width={28} height={28} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="text-indigo-500">
                  <path d="M22 11.08V12a10 10 0 11-5.93-9.14" strokeLinecap="round" strokeLinejoin="round" />
                  <polyline points="22,4 12,14.01 9,11.01" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              ),
            },
          ].map((item) => (
            <div key={item.step} className="relative">
              <div className="mb-4">{item.icon}</div>
              <div className="text-xs font-mono text-indigo-600 mb-2">
                STEP {item.step}
              </div>
              <h3 className="font-semibold text-gray-900 mb-2">{item.title}</h3>
              <p className="text-sm text-gray-600 leading-relaxed">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Value Props */}
      <section className="bg-gray-900 text-white py-20">
        <div className="max-w-7xl mx-auto px-6">
          <h2 className="text-2xl font-bold text-center mb-12">
            Built for Trust
          </h2>
          <div className="grid md:grid-cols-3 gap-8">
            {[
              {
                title: "No Silent Disqualifications",
                desc: "Ambiguous cases are flagged for human review. No bidder is rejected without a clear, documented reason.",
              },
              {
                title: "Complete Audit Trail",
                desc: "Every automated decision is logged with inputs, model used, confidence score, and reasoning chain.",
              },
              {
                title: "Explainable AI",
                desc: "Every verdict links to the specific document, page, and extracted value that drove the decision.",
              },
            ].map((prop) => (
              <div
                key={prop.title}
                className="p-6 rounded-xl bg-gray-800/50 border border-gray-700"
              >
                <h3 className="font-semibold text-white mb-3">{prop.title}</h3>
                <p className="text-sm text-gray-400 leading-relaxed">
                  {prop.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-gray-100 py-8">
        <div className="max-w-7xl mx-auto px-6 text-center text-sm text-gray-500">
          TenderIQ — AI for Bharat Hackathon 2025 | Theme 3: AI-Based Tender
          Evaluation by CRPF
        </div>
      </footer>

      {/* Login Modal */}
      {showLogin && <LoginModal onClose={() => setShowLogin(false)} />}
    </div>
  );
}
