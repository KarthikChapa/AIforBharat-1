"use client";

export default function AvailableTendersPage() {
  const tenders = [
    {
      id: "1",
      title: "Construction of Multi-Storey Residential Quarters (Type-III & Type-IV)",
      department: "CRPF",
      location: "Bengaluru, Karnataka",
      estimatedCost: "₹18.5 Crore",
      deadline: "15 Apr 2025",
      daysLeft: 5,
      criteria: ["Turnover ≥ ₹5Cr", "3+ Similar Works", "ISO 9001", "5+ Years"],
    },
    {
      id: "2",
      title: "Bridge Construction over River Tungabhadra",
      department: "NHAI",
      location: "Hubli, Karnataka",
      estimatedCost: "₹42 Crore",
      deadline: "22 Apr 2025",
      daysLeft: 12,
      criteria: ["Turnover ≥ ₹15Cr", "5+ Bridge Projects", "ISO 9001", "10+ Years"],
    },
    {
      id: "3",
      title: "Government Hospital Building (G+6)",
      department: "Karnataka PWD",
      location: "Mysuru, Karnataka",
      estimatedCost: "₹12 Crore",
      deadline: "30 Apr 2025",
      daysLeft: 20,
      criteria: ["Turnover ≥ ₹4Cr", "2+ Similar Works", "Valid GST"],
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Available Tenders</h1>
        <p className="text-sm text-gray-500 mt-1">Open tenders you can bid on</p>
      </div>

      <div className="grid gap-4">
        {tenders.map((tender) => (
          <div key={tender.id} className="bg-white rounded-xl border border-gray-100 shadow-sm p-5 hover:border-gray-200 transition">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-1">
                  <span className="px-2 py-0.5 bg-indigo-50 text-indigo-700 text-[10px] font-medium rounded">
                    {tender.department}
                  </span>
                  <span className="text-xs text-gray-400">{tender.location}</span>
                </div>
                <h3 className="font-semibold text-gray-900">{tender.title}</h3>
                <div className="flex items-center gap-4 mt-2 text-sm text-gray-600">
                  <span>Est. Cost: {tender.estimatedCost}</span>
                  <span>Deadline: {tender.deadline}</span>
                </div>
                <div className="flex flex-wrap gap-1.5 mt-3">
                  {tender.criteria.map((c) => (
                    <span key={c} className="px-2 py-0.5 bg-gray-100 text-gray-600 text-[10px] rounded">
                      {c}
                    </span>
                  ))}
                </div>
              </div>

              <div className="flex flex-col items-end gap-2 ml-4">
                <span className={`px-2 py-1 rounded text-xs font-medium ${
                  tender.daysLeft <= 7 ? "bg-red-50 text-red-700" : "bg-gray-100 text-gray-600"
                }`}>
                  {tender.daysLeft} days left
                </span>
                <button className="px-4 py-2 bg-slate-700 text-white text-sm font-medium rounded-lg hover:bg-slate-800 transition">
                  Apply / Submit Bid
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
