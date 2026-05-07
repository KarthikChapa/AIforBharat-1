"use client";

import Link from "next/link";

export default function AwardsPage() {
  const awards = [
    {
      tender: "Road Widening and Flyover Approach - Hebbal Junction",
      department: "NHAI",
      awardedTo: "Rajendra Construction Pvt. Ltd.",
      contractValue: "₹29.8 Crore",
      awardDate: "5 Mar 2025",
    },
    {
      tender: "Government School Building (G+3) - Tumkur",
      department: "Karnataka PWD",
      awardedTo: "Southern Infra Projects LLP",
      contractValue: "₹4.2 Crore",
      awardDate: "18 Feb 2025",
    },
    {
      tender: "Water Treatment Plant - Mandya",
      department: "BWSSB",
      awardedTo: "Kaveri Constructions",
      contractValue: "₹8.5 Crore",
      awardDate: "2 Jan 2025",
    },
  ];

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
            <Link href="/awards" className="text-sm text-indigo-600 font-medium">Awards</Link>
            <Link href="/about" className="text-sm text-gray-600 hover:text-gray-900">About</Link>
          </nav>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Published Awards</h1>
        <p className="text-sm text-gray-500 mb-8">Transparency in contract awards — who won and for how much</p>

        <div className="bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-100 bg-gray-50">
                <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Tender</th>
                <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Department</th>
                <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Awarded To</th>
                <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Contract Value</th>
                <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {awards.map((award, i) => (
                <tr key={i} className="hover:bg-gray-50/50">
                  <td className="px-5 py-4 text-sm font-medium text-gray-900">{award.tender}</td>
                  <td className="px-5 py-4 text-sm text-gray-600">{award.department}</td>
                  <td className="px-5 py-4 text-sm text-gray-900">{award.awardedTo}</td>
                  <td className="px-5 py-4 text-sm font-medium text-gray-900">{award.contractValue}</td>
                  <td className="px-5 py-4 text-sm text-gray-500">{award.awardDate}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </main>
    </div>
  );
}
