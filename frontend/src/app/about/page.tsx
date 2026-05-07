"use client";

import Link from "next/link";

export default function AboutPage() {
  return (
    <div className="min-h-screen bg-white">
      <header className="border-b border-gray-100 bg-white">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2">
            <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">TQ</span>
            </div>
            <span className="font-semibold text-gray-900 text-lg">TenderIQ</span>
          </Link>
          <nav className="flex items-center gap-6">
            <Link href="/tenders" className="text-sm text-gray-600 hover:text-gray-900">Tenders</Link>
            <Link href="/awards" className="text-sm text-gray-600 hover:text-gray-900">Awards</Link>
            <Link href="/about" className="text-sm text-indigo-600 font-medium">About</Link>
          </nav>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-6 py-12">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">How TenderIQ Works</h1>
        <p className="text-lg text-gray-600 mb-12">
          A hybrid AI system that combines machine learning models, deterministic rules,
          and large language models to evaluate tender eligibility — with full explainability.
        </p>

        {/* Architecture Overview */}
        <section className="mb-12">
          <h2 className="text-xl font-bold text-gray-900 mb-4">AI Architecture</h2>
          <div className="bg-gray-50 rounded-xl p-6 border border-gray-100">
            <div className="grid md:grid-cols-3 gap-6">
              <div className="text-center p-4">
                <div className="w-10 h-10 mx-auto mb-3 rounded-lg bg-gray-100 flex items-center justify-center">
                  <svg width={20} height={20} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="text-gray-600"><circle cx="12" cy="12" r="3" strokeLinecap="round" /><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42" strokeLinecap="round" /></svg>
                </div>
                <h3 className="font-semibold text-gray-900 mb-1">ML Models</h3>
                <p className="text-xs text-gray-600">
                  Document classification, NER for Indian formats, table extraction, confidence scoring
                </p>
              </div>
              <div className="text-center p-4">
                <div className="w-10 h-10 mx-auto mb-3 rounded-lg bg-gray-100 flex items-center justify-center">
                  <svg width={20} height={20} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="text-gray-600"><circle cx="12" cy="12" r="3" strokeLinecap="round" /><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 11-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33" strokeLinecap="round" /></svg>
                </div>
                <h3 className="font-semibold text-gray-900 mb-1">Rule Engine</h3>
                <p className="text-xs text-gray-600">
                  Deterministic checks: turnover thresholds, date validity, GSTIN format, document checklists
                </p>
              </div>
              <div className="text-center p-4">
                <div className="w-10 h-10 mx-auto mb-3 rounded-lg bg-gray-100 flex items-center justify-center">
                  <svg width={20} height={20} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="text-gray-600"><path d="M12 2a7 7 0 017 7c0 3-2 5.5-4 7.5S12 20 12 22c0-2-1-2.5-3-4.5S5 12 5 9a7 7 0 017-7z" strokeLinecap="round" strokeLinejoin="round" /></svg>
                </div>
                <h3 className="font-semibold text-gray-900 mb-1">LLM (Gemini)</h3>
                <p className="text-xs text-gray-600">
                  Criteria extraction from tenders, ambiguous text interpretation, explanation generation
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* Key Principles */}
        <section className="mb-12">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Key Principles</h2>
          <div className="space-y-4">
            {[
              {
                title: "Explainability First",
                desc: "Every verdict includes: which criterion was checked, which document was used, what value was extracted, and why the bidder passed or failed. One click from verdict to evidence.",
              },
              {
                title: "No Silent Disqualifications",
                desc: "When the system is uncertain (confidence < 60%), it routes the case to a human reviewer with the reason for ambiguity. No bidder is rejected without a clear, documented reason.",
              },
              {
                title: "Hybrid Intelligence",
                desc: "Rules handle what's deterministic (₹5Cr threshold is either met or not). ML handles document understanding. LLM handles ambiguous language. Each tool is used where it's strongest.",
              },
              {
                title: "Complete Audit Trail",
                desc: "Every action — from document upload to final verdict — is logged with timestamp, actor (human or AI model), inputs, and outputs. Suitable for formal government procurement audit.",
              },
            ].map((item) => (
              <div key={item.title} className="border border-gray-100 rounded-lg p-4">
                <h3 className="font-semibold text-gray-900 mb-1">{item.title}</h3>
                <p className="text-sm text-gray-600">{item.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Tech Stack */}
        <section className="mb-12">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Technology Stack</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {[
              "Next.js 14", "FastAPI", "LangGraph", "Google Gemini",
              "spaCy NER", "scikit-learn", "PostgreSQL", "Cloud Run (GCP)",
            ].map((tech) => (
              <div key={tech} className="px-3 py-2 bg-gray-50 border border-gray-100 rounded-lg text-sm text-gray-700 text-center">
                {tech}
              </div>
            ))}
          </div>
        </section>

        {/* Hackathon Context */}
        <section className="bg-indigo-50 rounded-xl p-6 border border-indigo-100">
          <h2 className="text-lg font-bold text-indigo-900 mb-2">AI for Bharat Hackathon 2025</h2>
          <p className="text-sm text-indigo-700">
            Theme 3: AI-Based Tender Evaluation and Eligibility Analysis for Government Procurement by CRPF.
            Built by Team TenderIQ for the PAN IIT Bangalore Alumni Association hackathon.
          </p>
        </section>
      </main>
    </div>
  );
}
