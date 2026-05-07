"use client";

export default function SubmissionsPage() {
  const submissions = [
    {
      id: "sub_001",
      tender: "Construction of Multi-Storey Residential Quarters - CRPF",
      submitted: "10 Apr 2025",
      status: "under_evaluation",
      documents: 5,
    },
    {
      id: "sub_002",
      tender: "Office Building Construction - CPWD Chennai",
      submitted: "28 Mar 2025",
      status: "eligible",
      documents: 5,
    },
    {
      id: "sub_003",
      tender: "Road Widening Project - NHAI Hubli",
      submitted: "15 Feb 2025",
      status: "not_eligible",
      documents: 4,
    },
  ];

  const statusConfig: Record<string, { label: string; color: string }> = {
    submitted: { label: "Submitted", color: "bg-blue-50 text-blue-700" },
    under_evaluation: { label: "Under Evaluation", color: "bg-amber-50 text-amber-700" },
    eligible: { label: "Eligible", color: "bg-green-50 text-green-700" },
    not_eligible: { label: "Not Eligible", color: "bg-red-50 text-red-700" },
    needs_review: { label: "Needs Review", color: "bg-purple-50 text-purple-700" },
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">My Submissions</h1>
        <p className="text-sm text-gray-500 mt-1">Track the status of your bid submissions</p>
      </div>

      <div className="bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-100 bg-gray-50">
              <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Tender</th>
              <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Submitted</th>
              <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Documents</th>
              <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-50">
            {submissions.map((sub) => (
              <tr key={sub.id} className="hover:bg-gray-50/50">
                <td className="px-5 py-4 text-sm font-medium text-gray-900 max-w-xs truncate">
                  {sub.tender}
                </td>
                <td className="px-5 py-4 text-sm text-gray-600">{sub.submitted}</td>
                <td className="px-5 py-4 text-sm text-gray-600">{sub.documents} files</td>
                <td className="px-5 py-4">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${statusConfig[sub.status]?.color}`}>
                    {statusConfig[sub.status]?.label}
                  </span>
                </td>
                <td className="px-5 py-4">
                  <button className="text-sm text-indigo-600 hover:text-indigo-800 font-medium">
                    View Details
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
