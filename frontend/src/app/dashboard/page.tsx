"use client";

import Link from "next/link";

export default function PublicDashboardPage() {
  return (
    <div className="min-h-screen bg-gray-50">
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
            <Link href="/dashboard" className="text-sm text-indigo-600 font-medium">Dashboard</Link>
            <Link href="/about" className="text-sm text-gray-600 hover:text-gray-900">About</Link>
          </nav>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Public Dashboard</h1>
        <p className="text-sm text-gray-500 mb-8">Aggregate procurement performance metrics</p>

        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          {[
            { label: "Tenders This Quarter", value: "12" },
            { label: "Avg Bids Per Tender", value: "3.9" },
            { label: "Avg Cycle Time", value: "18 days" },
            { label: "Digital Adoption", value: "85%" },
          ].map((kpi) => (
            <div key={kpi.label} className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
              <div className="text-sm text-gray-500">{kpi.label}</div>
              <div className="text-2xl font-bold text-gray-900 mt-1">{kpi.value}</div>
            </div>
          ))}
        </div>

        {/* Charts */}
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
            <h3 className="font-semibold text-gray-900 mb-4">Tenders by Department</h3>
            <div className="space-y-3">
              {[
                { dept: "CRPF", count: 4, pct: 33 },
                { dept: "CPWD", count: 3, pct: 25 },
                { dept: "Karnataka PWD", count: 3, pct: 25 },
                { dept: "NHAI", count: 2, pct: 17 },
              ].map((item) => (
                <div key={item.dept}>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-gray-600">{item.dept}</span>
                    <span className="font-medium text-gray-900">{item.count}</span>
                  </div>
                  <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                    <div className="h-full bg-indigo-500 rounded-full" style={{ width: `${item.pct}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
            <h3 className="font-semibold text-gray-900 mb-4">Evaluation Outcomes</h3>
            <div className="flex items-center justify-center h-48">
              <div className="flex gap-8">
                {[
                  { label: "Eligible", value: 18, color: "bg-green-500" },
                  { label: "Not Eligible", value: 21, color: "bg-red-400" },
                  { label: "Under Review", value: 8, color: "bg-amber-400" },
                ].map((item) => (
                  <div key={item.label} className="text-center">
                    <div className={`w-16 h-16 rounded-full ${item.color} flex items-center justify-center mx-auto mb-2`}>
                      <span className="text-white font-bold">{item.value}</span>
                    </div>
                    <span className="text-xs text-gray-500">{item.label}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
