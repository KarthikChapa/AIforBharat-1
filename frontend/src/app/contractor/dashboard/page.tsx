"use client";

export default function ContractorDashboard() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">My Dashboard</h1>
        <p className="text-sm text-gray-500 mt-1">
          Track your bids and performance
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Active Bids", value: "2", sub: "Under evaluation" },
          { label: "Pending Results", value: "1", sub: "Awaiting review" },
          { label: "Performance Score", value: "82/100", sub: "Good standing" },
          { label: "Available Tenders", value: "3", sub: "Open for bidding" },
        ].map((kpi) => (
          <div key={kpi.label} className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
            <div className="text-sm text-gray-500">{kpi.label}</div>
            <div className="text-2xl font-bold text-gray-900 mt-1">{kpi.value}</div>
            <div className="text-xs text-gray-400 mt-2">{kpi.sub}</div>
          </div>
        ))}
      </div>

      {/* Recent Activity */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm">
        <div className="px-5 py-4 border-b border-gray-50">
          <h2 className="font-semibold text-gray-900">Recent Activity</h2>
        </div>
        <div className="divide-y divide-gray-50">
          {[
            { event: "Bid submitted for CRPF Residential Quarters", time: "2 days ago", status: "submitted" },
            { event: "Evaluation complete for MES Office Building", time: "5 days ago", status: "eligible" },
            { event: "New tender available: PWD Road Widening", time: "1 week ago", status: "new" },
          ].map((item) => (
            <div key={item.event} className="px-5 py-3.5 flex items-center justify-between">
              <div className="text-sm text-gray-700">{item.event}</div>
              <div className="flex items-center gap-3">
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-medium ${
                  item.status === "eligible" ? "bg-green-50 text-green-700" :
                  item.status === "submitted" ? "bg-blue-50 text-blue-700" :
                  "bg-indigo-50 text-indigo-700"
                }`}>
                  {item.status}
                </span>
                <span className="text-xs text-gray-400">{item.time}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Upcoming Deadlines */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
        <h2 className="font-semibold text-gray-900 mb-4">Upcoming Deadlines</h2>
        <div className="space-y-3">
          {[
            { tender: "CRPF Residential Quarters - Bengaluru", deadline: "15 Apr 2025", days: 5 },
            { tender: "NHAI Bridge Construction - Hubli", deadline: "22 Apr 2025", days: 12 },
          ].map((item) => (
            <div key={item.tender} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div>
                <div className="text-sm font-medium text-gray-900">{item.tender}</div>
                <div className="text-xs text-gray-500">Deadline: {item.deadline}</div>
              </div>
              <span className={`px-2 py-1 rounded text-xs font-medium ${
                item.days <= 7 ? "bg-red-50 text-red-700" : "bg-gray-100 text-gray-600"
              }`}>
                {item.days} days left
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
