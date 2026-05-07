"use client";

export default function ReviewQueuePage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Review Queue</h1>
        <p className="text-sm text-gray-500 mt-1">
          Items flagged for human review — ambiguous cases that need officer judgment
        </p>
      </div>

      {/* Review Items */}
      <div className="space-y-4">
        {[
          {
            bidder: "Southern Infra Projects LLP",
            criterion: "Average Annual Turnover ≥ ₹5 Crore",
            reason: "Average turnover is ₹4,98,86,667 — only ₹1,13,333 below threshold (0.02% shortfall). Auditor notes alternative revenue recognition could bring it above threshold.",
            aiSuggestion: "BORDERLINE - Marginal shortfall, auditor provides alternative calculation",
            confidence: 0.5,
          },
          {
            bidder: "Southern Infra Projects LLP",
            criterion: "Valid ISO 9001:2015 Certification",
            reason: "Certificate expired on 4 January 2025 (101 days before submission). However, renewal application was submitted on 15 December 2024 and is pending. Second surveillance audit was completed successfully.",
            aiSuggestion: "EXPIRED but renewal in progress — may be acceptable per procurement discretion",
            confidence: 0.5,
          },
        ].map((item, i) => (
          <div key={i} className="bg-white rounded-xl border border-amber-100 shadow-sm overflow-hidden">
            <div className="px-5 py-3 bg-amber-50/50 border-b border-amber-100 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <span className="w-6 h-6 bg-amber-100 text-amber-700 rounded-full flex items-center justify-center text-xs font-bold">
                  ?
                </span>
                <span className="text-sm font-medium text-gray-900">{item.bidder}</span>
              </div>
              <span className="text-xs text-amber-600 font-medium">
                Confidence: {(item.confidence * 100).toFixed(0)}%
              </span>
            </div>

            <div className="p-5 space-y-4">
              <div>
                <div className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1">
                  Criterion
                </div>
                <div className="text-sm font-medium text-gray-900">{item.criterion}</div>
              </div>

              <div>
                <div className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1">
                  Reason for Review
                </div>
                <div className="text-sm text-gray-700 bg-gray-50 rounded-lg p-3">
                  {item.reason}
                </div>
              </div>

              <div>
                <div className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1">
                  AI Assessment
                </div>
                <div className="text-sm text-amber-700 bg-amber-50 rounded-lg p-3 italic">
                  {item.aiSuggestion}
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-3 pt-2 border-t border-gray-100">
                <button className="px-4 py-2 bg-green-600 text-white text-sm font-medium rounded-lg hover:bg-green-700 transition">
                  ✓ Approve (Mark Eligible)
                </button>
                <button className="px-4 py-2 bg-red-600 text-white text-sm font-medium rounded-lg hover:bg-red-700 transition">
                  ✗ Reject (Mark Ineligible)
                </button>
                <button className="px-4 py-2 bg-white text-gray-700 text-sm font-medium rounded-lg border border-gray-200 hover:border-gray-300 transition">
                  Add Note
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
