"use client";

import Link from "next/link";

export default function PublicTendersPage() {
  const tenders = [
    {
      id: "1",
      title: "Construction of Multi-Storey Residential Quarters (Type-III & Type-IV) for CRPF Personnel",
      department: "CRPF",
      estimatedCost: "₹18.5 Crore",
      deadline: "15 Apr 2025",
      status: "under_evaluation",
      bids: 3,
    },
    {
      id: "2",
      title: "Office Building Construction at Nungambakkam, Chennai",
      department: "CPWD",
      estimatedCost: "₹8.2 Crore",
      deadline: "30 Apr 2025",
      status: "open",
      bids: 0,
    },
    {
      id: "3",
      title: "Road Widening and Flyover Approach - Hebbal Junction",
      department: "NHAI",
      estimatedCost: "₹32 Crore",
      deadline: "10 Mar 2025",
      status: "awarded",
      bids: 6,
    },
  ];

  const statusConfig: Record<string, { label: string; color: string }> = {
    open: { label: "Open for Bidding", color: "bg-blue-50 text-blue-700" },
    under_evaluation: { label: "Under Evaluation", color: "bg-amber-50 text-amber-700" },
    awarded: { label: "Awarded", color: "bg-green-50 text-green-700" },
    closed: { label: "Closed", color: "bg-gray-100 text-gray-600" },
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="border-b border-gray-100 bg-white">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2">
            <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">TQ</span>
            </div>
            <span className="font-semibold text-gray-900 text-lg">TenderIQ</span>
          </Link>
          <nav className="flex items-center gap-6">
            <Link href="/tenders" className="text-sm text-indigo-600 font-medium">Tenders</Link>
            <Link href="/awards" className="text-sm text-gray-600 hover:text-gray-900">Awards</Link>
            <Link href="/about" className="text-sm text-gray-600 hover:text-gray-900">About</Link>
          </nav>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Active Tenders</h1>
        <p className="text-sm text-gray-500 mb-8">Published government procurement tenders</p>

        <div className="space-y-4">
          {tenders.map((tender) => (
            <div key={tender.id} className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
              <div className="flex items-start justify-between">
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <span className="px-2 py-0.5 bg-indigo-50 text-indigo-700 text-[10px] font-medium rounded">
                      {tender.department}
                    </span>
                    <span className={`px-2 py-0.5 rounded-full text-[10px] font-medium ${statusConfig[tender.status]?.color}`}>
                      {statusConfig[tender.status]?.label}
                    </span>
                  </div>
                  <h2 className="font-semibold text-gray-900 mt-1">{tender.title}</h2>
                  <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
                    <span>Est. Cost: {tender.estimatedCost}</span>
                    <span>Deadline: {tender.deadline}</span>
                    <span>{tender.bids} bids received</span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
