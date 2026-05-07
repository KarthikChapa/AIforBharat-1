"use client";

export default function AuditTrailPage() {
  const auditEntries = [
    { time: "2025-04-16 11:45:23", action: "evaluation_complete", actor: "System (AI)", details: "Bidder 'Rajendra Construction' evaluated: ELIGIBLE (confidence: 0.96)", entity: "eval_001" },
    { time: "2025-04-16 11:45:20", action: "criterion_evaluated", actor: "Rule Engine", details: "C_TURNOVER: PASS — Avg turnover ₹8.68Cr >= ₹5Cr threshold", entity: "eval_001" },
    { time: "2025-04-16 11:45:18", action: "criterion_evaluated", actor: "Rule Engine", details: "C_EXPERIENCE: PASS — 4 qualifying works found (need 3)", entity: "eval_001" },
    { time: "2025-04-16 11:45:15", action: "documents_parsed", actor: "NER + Classifier", details: "5 documents classified: financial_statement, gst_certificate, iso_certificate, experience_certificate, company_profile", entity: "eval_001" },
    { time: "2025-04-16 11:45:10", action: "evaluation_started", actor: "Operator: Priya Sharma", details: "Triggered evaluation for tender CRPF/CE/WORKS/2025-26/NIT-047", entity: "eval_001" },
    { time: "2025-04-16 11:30:00", action: "criteria_confirmed", actor: "Operator: Priya Sharma", details: "7 criteria confirmed for tender NIT-047", entity: "tender_001" },
    { time: "2025-04-16 11:25:00", action: "criteria_extracted", actor: "System (Gemini + NER)", details: "Extracted 7 eligibility criteria from tender document", entity: "tender_001" },
    { time: "2025-04-16 11:20:00", action: "tender_uploaded", actor: "Operator: Priya Sharma", details: "Uploaded tender document: sample_tender_construction.pdf (24 pages)", entity: "tender_001" },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Audit Trail</h1>
        <p className="text-sm text-gray-500 mt-1">
          Complete log of all system actions — every decision is traceable
        </p>
      </div>

      {/* Filters */}
      <div className="flex gap-3">
        <input
          type="text"
          placeholder="Search actions..."
          className="px-3 py-2 border border-gray-200 rounded-lg text-sm w-64 focus:outline-none focus:ring-2 focus:ring-teal-500/20"
        />
        <select className="px-3 py-2 border border-gray-200 rounded-lg text-sm text-gray-600">
          <option>All Actors</option>
          <option>System (AI)</option>
          <option>Rule Engine</option>
          <option>Operator</option>
        </select>
        <select className="px-3 py-2 border border-gray-200 rounded-lg text-sm text-gray-600">
          <option>All Actions</option>
          <option>evaluation_*</option>
          <option>criterion_*</option>
          <option>tender_*</option>
        </select>
      </div>

      {/* Audit Table */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-100 bg-gray-50">
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Timestamp</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Action</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actor</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Details</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-50 font-mono text-xs">
            {auditEntries.map((entry, i) => (
              <tr key={i} className="hover:bg-gray-50/50">
                <td className="px-4 py-3 text-gray-500 whitespace-nowrap">{entry.time}</td>
                <td className="px-4 py-3">
                  <span className="px-1.5 py-0.5 bg-gray-100 text-gray-700 rounded text-[10px]">
                    {entry.action}
                  </span>
                </td>
                <td className="px-4 py-3 text-gray-600">{entry.actor}</td>
                <td className="px-4 py-3 text-gray-700 max-w-md truncate">{entry.details}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
