"use client";

export default function OperatorDashboard() {
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-sm text-gray-500 mt-1">
          Overview of tender evaluation activity
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Tenders Processed", value: "12", change: "+3 this month", color: "teal" },
          { label: "Bidders Evaluated", value: "47", change: "+12 this week", color: "blue" },
          { label: "Avg Processing Time", value: "2.5 hrs", change: "-40% vs manual", color: "green" },
          { label: "Review Queue", value: "2", change: "Pending review", color: "amber" },
        ].map((kpi) => (
          <div
            key={kpi.label}
            className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm"
          >
            <div className="text-sm text-gray-500">{kpi.label}</div>
            <div className="text-2xl font-bold text-gray-900 mt-1">{kpi.value}</div>
            <div className="text-xs text-gray-400 mt-2">{kpi.change}</div>
          </div>
        ))}
      </div>

      {/* Two Column Layout */}
      <div className="grid lg:grid-cols-3 gap-6">
        {/* Recent Activity */}
        <div className="lg:col-span-2 bg-white rounded-xl border border-gray-100 shadow-sm">
          <div className="px-5 py-4 border-b border-gray-50">
            <h2 className="font-semibold text-gray-900">Recent Evaluations</h2>
          </div>
          <div className="divide-y divide-gray-50">
            {[
              {
                tender: "CRPF Residential Quarters - Bengaluru",
                bidders: 3,
                status: "completed",
                time: "2 hours ago",
                result: "1 eligible, 1 ineligible, 1 review",
              },
              {
                tender: "MES Office Building - Chennai",
                bidders: 5,
                status: "in_progress",
                time: "5 hours ago",
                result: "Processing...",
              },
              {
                tender: "PWD Road Widening - Mysuru",
                bidders: 4,
                status: "completed",
                time: "1 day ago",
                result: "2 eligible, 2 ineligible",
              },
            ].map((item) => (
              <div key={item.tender} className="px-5 py-3.5 flex items-center justify-between">
                <div>
                  <div className="text-sm font-medium text-gray-900">{item.tender}</div>
                  <div className="text-xs text-gray-500 mt-0.5">
                    {item.bidders} bidders • {item.result}
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <span
                    className={`px-2 py-0.5 rounded-full text-[10px] font-medium ${
                      item.status === "completed"
                        ? "bg-green-50 text-green-700"
                        : "bg-amber-50 text-amber-700"
                    }`}
                  >
                    {item.status === "completed" ? "Completed" : "In Progress"}
                  </span>
                  <span className="text-xs text-gray-400">{item.time}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Verdict Distribution */}
        <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
          <h2 className="font-semibold text-gray-900 mb-4">Verdict Distribution</h2>
          <div className="space-y-4">
            {[
              { label: "Eligible", count: 18, pct: 38, color: "bg-green-500" },
              { label: "Not Eligible", count: 21, pct: 45, color: "bg-red-500" },
              { label: "Needs Review", count: 8, pct: 17, color: "bg-amber-500" },
            ].map((item) => (
              <div key={item.label}>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-600">{item.label}</span>
                  <span className="font-medium text-gray-900">{item.count}</span>
                </div>
                <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full ${item.color}`}
                    style={{ width: `${item.pct}%` }}
                  />
                </div>
              </div>
            ))}
          </div>

          {/* Quick Actions */}
          <div className="mt-6 pt-4 border-t border-gray-100 space-y-2">
            <button className="w-full px-3 py-2 bg-teal-600 text-white text-sm font-medium rounded-lg hover:bg-teal-700 transition">
              New Evaluation
            </button>
            <button className="w-full px-3 py-2 bg-white text-gray-700 text-sm font-medium rounded-lg border border-gray-200 hover:border-gray-300 transition">
              View Review Queue (2)
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
