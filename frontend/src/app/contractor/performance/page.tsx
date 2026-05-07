"use client";

export default function PerformancePage() {
  const scores = {
    overall: 82,
    dimensions: [
      { label: "Timeliness", score: 85, max: 100 },
      { label: "Quality", score: 90, max: 100 },
      { label: "Compliance", score: 78, max: 100 },
      { label: "Cost Mgmt", score: 80, max: 100 },
      { label: "Communication", score: 75, max: 100 },
    ],
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">My Performance</h1>
        <p className="text-sm text-gray-500 mt-1">
          Your contractor performance score across all projects
        </p>
      </div>

      {/* Overall Score */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-6 text-center">
        <div className="inline-flex items-center justify-center w-32 h-32 rounded-full border-8 border-green-100">
          <div>
            <div className="text-3xl font-bold text-gray-900">{scores.overall}</div>
            <div className="text-xs text-gray-500">out of 100</div>
          </div>
        </div>
        <div className="mt-4">
          <span className="px-3 py-1 bg-green-50 text-green-700 text-sm font-medium rounded-full">
            Good Standing
          </span>
        </div>
      </div>

      {/* Dimension Scores */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-6">
        <h2 className="font-semibold text-gray-900 mb-4">Score Breakdown</h2>
        <div className="space-y-4">
          {scores.dimensions.map((dim) => (
            <div key={dim.label}>
              <div className="flex justify-between text-sm mb-1.5">
                <span className="text-gray-700 font-medium">{dim.label}</span>
                <span className="text-gray-900 font-semibold">{dim.score}/{dim.max}</span>
              </div>
              <div className="h-3 bg-gray-100 rounded-full overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all ${
                    dim.score >= 85 ? "bg-green-500" :
                    dim.score >= 70 ? "bg-teal-500" :
                    "bg-amber-500"
                  }`}
                  style={{ width: `${dim.score}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Past Projects */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm">
        <div className="px-5 py-4 border-b border-gray-50">
          <h2 className="font-semibold text-gray-900">Project History</h2>
        </div>
        <div className="divide-y divide-gray-50">
          {[
            { project: "G+4 Residential Quarters - CISF Campus", score: 88, year: 2023 },
            { project: "G+5 Hostel Building - Tumkur Road", score: 82, year: 2024 },
            { project: "G+4 Married Accommodation - Military Station", score: 91, year: 2022 },
          ].map((p) => (
            <div key={p.project} className="px-5 py-3.5 flex items-center justify-between">
              <div>
                <div className="text-sm font-medium text-gray-900">{p.project}</div>
                <div className="text-xs text-gray-500">Completed {p.year}</div>
              </div>
              <span className={`px-2.5 py-1 rounded-full text-xs font-medium ${
                p.score >= 85 ? "bg-green-50 text-green-700" : "bg-teal-50 text-teal-700"
              }`}>
                Score: {p.score}
              </span>
            </div>
          ))}
        </div>
      </div>

      <div className="text-xs text-gray-400 text-center">
        * Performance scores are calculated based on timeliness, quality, compliance, cost management, and communication across all completed projects.
      </div>
    </div>
  );
}
