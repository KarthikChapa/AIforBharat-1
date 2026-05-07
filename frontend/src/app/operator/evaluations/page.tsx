"use client";

import { useState } from "react";

// Mock evaluation data matching our test documents
const mockEvaluation = {
  tender: "Construction of Multi-Storey Residential Quarters - CRPF Bengaluru",
  criteria: [
    { id: "C1", label: "Similar Works (≥3)", category: "technical" },
    { id: "C2", label: "Years of Operation (≥5)", category: "technical" },
    { id: "C4", label: "Avg Turnover (≥₹5Cr)", category: "financial" },
    { id: "C5", label: "Positive Net Worth", category: "financial" },
    { id: "C6", label: "Valid GST", category: "compliance" },
    { id: "C7", label: "Valid ISO 9001", category: "compliance" },
  ],
  bidders: [
    {
      name: "Rajendra Construction Pvt. Ltd.",
      overall: "ELIGIBLE",
      verdicts: ["ELIGIBLE", "ELIGIBLE", "ELIGIBLE", "ELIGIBLE", "ELIGIBLE", "ELIGIBLE"],
      confidences: [1.0, 1.0, 1.0, 1.0, 1.0, 1.0],
    },
    {
      name: "Gupta Builders",
      overall: "NOT_ELIGIBLE",
      verdicts: ["NOT_ELIGIBLE", "NOT_ELIGIBLE", "NOT_ELIGIBLE", "ELIGIBLE", "ELIGIBLE", "NOT_ELIGIBLE"],
      confidences: [1.0, 1.0, 1.0, 1.0, 1.0, 1.0],
    },
    {
      name: "Southern Infra Projects LLP",
      overall: "NEEDS_MANUAL_REVIEW",
      verdicts: ["NEEDS_MANUAL_REVIEW", "ELIGIBLE", "NEEDS_MANUAL_REVIEW", "ELIGIBLE", "ELIGIBLE", "NEEDS_MANUAL_REVIEW"],
      confidences: [0.4, 1.0, 0.5, 1.0, 1.0, 0.5],
    },
  ],
};

const verdictColors: Record<string, string> = {
  ELIGIBLE: "bg-green-100 text-green-800 border-green-200",
  NOT_ELIGIBLE: "bg-red-100 text-red-800 border-red-200",
  NEEDS_MANUAL_REVIEW: "bg-amber-100 text-amber-800 border-amber-200",
};

const verdictLabels: Record<string, string> = {
  ELIGIBLE: "✓",
  NOT_ELIGIBLE: "✗",
  NEEDS_MANUAL_REVIEW: "?",
};

export default function EvaluationsPage() {
  const [selectedCell, setSelectedCell] = useState<{ bidder: number; criterion: number } | null>(null);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Evaluation Results</h1>
          <p className="text-sm text-gray-500 mt-1">{mockEvaluation.tender}</p>
        </div>
        <button className="px-4 py-2 bg-teal-600 text-white text-sm font-medium rounded-lg hover:bg-teal-700 transition">
          Export Report
        </button>
      </div>

      {/* Evaluation Matrix */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-100">
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider bg-gray-50 sticky left-0">
                  Bidder
                </th>
                {mockEvaluation.criteria.map((c) => (
                  <th
                    key={c.id}
                    className="px-3 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider bg-gray-50 min-w-[120px]"
                  >
                    <div>{c.label}</div>
                    <div className={`mt-1 text-[9px] font-normal ${
                      c.category === "technical" ? "text-blue-500" :
                      c.category === "financial" ? "text-green-500" : "text-purple-500"
                    }`}>
                      {c.category}
                    </div>
                  </th>
                ))}
                <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider bg-gray-50">
                  Overall
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {mockEvaluation.bidders.map((bidder, bi) => (
                <tr key={bidder.name} className="hover:bg-gray-50/50">
                  <td className="px-4 py-3 text-sm font-medium text-gray-900 sticky left-0 bg-white">
                    {bidder.name}
                  </td>
                  {bidder.verdicts.map((verdict, ci) => (
                    <td key={ci} className="px-3 py-3 text-center">
                      <button
                        onClick={() => setSelectedCell({ bidder: bi, criterion: ci })}
                        className={`inline-flex items-center justify-center w-8 h-8 rounded-lg border text-sm font-bold transition hover:scale-110 ${verdictColors[verdict]}`}
                        title={verdict}
                      >
                        {verdictLabels[verdict]}
                      </button>
                    </td>
                  ))}
                  <td className="px-4 py-3 text-center">
                    <span
                      className={`inline-flex px-2.5 py-1 rounded-full text-xs font-medium ${verdictColors[bidder.overall]}`}
                    >
                      {bidder.overall.replace(/_/g, " ")}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Detail Panel */}
      {selectedCell && (
        <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold text-gray-900">Verdict Detail</h3>
            <button
              onClick={() => setSelectedCell(null)}
              className="text-gray-400 hover:text-gray-600"
            >
              ✕
            </button>
          </div>

          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <div className="text-sm text-gray-500 mb-1">Bidder</div>
              <div className="font-medium text-gray-900">
                {mockEvaluation.bidders[selectedCell.bidder].name}
              </div>
            </div>
            <div>
              <div className="text-sm text-gray-500 mb-1">Criterion</div>
              <div className="font-medium text-gray-900">
                {mockEvaluation.criteria[selectedCell.criterion].label}
              </div>
            </div>
            <div>
              <div className="text-sm text-gray-500 mb-1">Verdict</div>
              <span className={`inline-flex px-2.5 py-1 rounded-full text-xs font-medium ${
                verdictColors[mockEvaluation.bidders[selectedCell.bidder].verdicts[selectedCell.criterion]]
              }`}>
                {mockEvaluation.bidders[selectedCell.bidder].verdicts[selectedCell.criterion].replace(/_/g, " ")}
              </span>
            </div>
            <div>
              <div className="text-sm text-gray-500 mb-1">Confidence</div>
              <div className="font-medium text-gray-900">
                {(mockEvaluation.bidders[selectedCell.bidder].confidences[selectedCell.criterion] * 100).toFixed(0)}%
              </div>
            </div>
            <div className="md:col-span-2">
              <div className="text-sm text-gray-500 mb-1">Explanation</div>
              <div className="text-sm text-gray-700 bg-gray-50 rounded-lg p-3">
                Average annual turnover is ₹86,778,333 which meets the minimum requirement of ₹50,000,000.
                Computed from FY 2023-24 (₹9.85 Cr) + FY 2022-23 (₹8.72 Cr) + FY 2021-22 (₹7.46 Cr).
              </div>
            </div>
            <div className="md:col-span-2">
              <div className="text-sm text-gray-500 mb-1">Source Document</div>
              <div className="text-sm text-indigo-600 hover:underline cursor-pointer flex items-center gap-1.5">
                <svg width={14} height={14} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" className="text-indigo-500">
                  <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" />
                  <polyline points="14,2 14,8 20,8" />
                </svg>
                financial_statement.md — Page 1
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Legend */}
      <div className="flex items-center gap-6 text-xs text-gray-500">
        <div className="flex items-center gap-2">
          <span className="w-6 h-6 rounded border bg-green-100 border-green-200 flex items-center justify-center text-green-800 font-bold">✓</span>
          Eligible
        </div>
        <div className="flex items-center gap-2">
          <span className="w-6 h-6 rounded border bg-red-100 border-red-200 flex items-center justify-center text-red-800 font-bold">✗</span>
          Not Eligible
        </div>
        <div className="flex items-center gap-2">
          <span className="w-6 h-6 rounded border bg-amber-100 border-amber-200 flex items-center justify-center text-amber-800 font-bold">?</span>
          Needs Manual Review
        </div>
      </div>
    </div>
  );
}
