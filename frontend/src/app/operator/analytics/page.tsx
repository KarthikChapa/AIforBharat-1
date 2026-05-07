"use client";

export default function AnalyticsPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
          <p className="text-sm text-gray-500 mt-1">
            Procurement performance insights and trends
          </p>
        </div>
        <span className="px-2 py-1 bg-gray-100 text-gray-500 text-xs font-medium rounded">
          DEMO DATA
        </span>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
          <div className="text-sm text-gray-500">Avg Cycle Time</div>
          <div className="text-3xl font-bold text-gray-900 mt-1">18 days</div>
          <div className="text-xs text-green-600 mt-2">↓ 42% vs last quarter</div>
        </div>
        <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
          <div className="text-sm text-gray-500">Cost Savings</div>
          <div className="text-3xl font-bold text-gray-900 mt-1">₹2.4 Cr</div>
          <div className="text-xs text-green-600 mt-2">↑ From process efficiency</div>
        </div>
        <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
          <div className="text-sm text-gray-500">Compliance Rate</div>
          <div className="text-3xl font-bold text-gray-900 mt-1">94%</div>
          <div className="text-xs text-green-600 mt-2">↑ 12% improvement</div>
        </div>
      </div>

      {/* Charts (Static Mockups) */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
          <h3 className="font-semibold text-gray-900 mb-4">Processing Time Trend</h3>
          <div className="h-48 flex items-end gap-2 px-4">
            {[45, 38, 32, 28, 22, 18, 15, 12, 10, 8, 6, 5].map((val, i) => (
              <div key={i} className="flex-1 flex flex-col items-center gap-1">
                <div
                  className="w-full bg-teal-500/80 rounded-t"
                  style={{ height: `${val * 3}px` }}
                />
                <span className="text-[9px] text-gray-400">
                  {["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"][i]}
                </span>
              </div>
            ))}
          </div>
          <div className="text-xs text-gray-400 text-center mt-2">Days to complete evaluation</div>
        </div>

        <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
          <h3 className="font-semibold text-gray-900 mb-4">Supplier Performance Heatmap</h3>
          <div className="grid grid-cols-5 gap-1">
            {Array.from({ length: 25 }, (_, i) => {
              const intensity = Math.random();
              const color = intensity > 0.7 ? "bg-green-500" : intensity > 0.4 ? "bg-green-300" : intensity > 0.2 ? "bg-yellow-300" : "bg-red-300";
              return (
                <div key={i} className={`h-8 rounded ${color} opacity-80`} />
              );
            })}
          </div>
          <div className="flex justify-between text-[9px] text-gray-400 mt-2">
            <span>Low Performance</span>
            <span>High Performance</span>
          </div>
        </div>
      </div>
    </div>
  );
}
