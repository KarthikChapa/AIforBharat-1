"use client";

import { useState } from "react";

export default function TendersPage() {
  const [showUpload, setShowUpload] = useState(false);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Tenders</h1>
          <p className="text-sm text-gray-500 mt-1">Manage tender documents and criteria extraction</p>
        </div>
        <button
          onClick={() => setShowUpload(true)}
          className="px-4 py-2 bg-teal-600 text-white text-sm font-medium rounded-lg hover:bg-teal-700 transition"
        >
          + Upload New Tender
        </button>
      </div>

      {/* Tender List */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-100 bg-gray-50">
              <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Tender</th>
              <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Department</th>
              <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Est. Cost</th>
              <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Deadline</th>
              <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">Criteria</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-50">
            <tr className="hover:bg-gray-50/50">
              <td className="px-5 py-4 text-sm font-medium text-gray-900">
                Construction of Multi-Storey Residential Quarters
              </td>
              <td className="px-5 py-4 text-sm text-gray-600">CRPF</td>
              <td className="px-5 py-4 text-sm text-gray-600">₹18.5 Cr</td>
              <td className="px-5 py-4 text-sm text-gray-600">15 Apr 2025</td>
              <td className="px-5 py-4">
                <span className="px-2 py-0.5 bg-green-50 text-green-700 text-xs font-medium rounded-full">
                  Evaluated
                </span>
              </td>
              <td className="px-5 py-4 text-sm text-gray-600">7 extracted</td>
            </tr>
            <tr className="hover:bg-gray-50/50">
              <td className="px-5 py-4 text-sm font-medium text-gray-900">
                Office Building Construction - Nungambakkam
              </td>
              <td className="px-5 py-4 text-sm text-gray-600">CPWD</td>
              <td className="px-5 py-4 text-sm text-gray-600">₹8.2 Cr</td>
              <td className="px-5 py-4 text-sm text-gray-600">30 Apr 2025</td>
              <td className="px-5 py-4">
                <span className="px-2 py-0.5 bg-blue-50 text-blue-700 text-xs font-medium rounded-full">
                  Criteria Confirmed
                </span>
              </td>
              <td className="px-5 py-4 text-sm text-gray-600">5 extracted</td>
            </tr>
          </tbody>
        </table>
      </div>

      {/* Upload Modal */}
      {showUpload && (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
          <div className="absolute inset-0 bg-black/40 backdrop-blur-sm" onClick={() => setShowUpload(false)} />
          <div className="relative bg-white rounded-2xl shadow-2xl w-full max-w-lg mx-4 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Upload Tender Document</h2>

            <div className="border-2 border-dashed border-gray-200 rounded-xl p-8 text-center hover:border-teal-300 transition cursor-pointer">
              <div className="w-12 h-12 mx-auto mb-3 rounded-full bg-gray-100 flex items-center justify-center">
                <svg width={24} height={24} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className="text-gray-400">
                  <polyline points="16,16 12,12 8,16" />
                  <line x1="12" y1="12" x2="12" y2="21" />
                  <path d="M20.39 18.39A5 5 0 0018 9h-1.26A8 8 0 103 16.3" />
                </svg>
              </div>
              <p className="text-sm text-gray-600">
                Drag & drop your tender document here, or click to browse
              </p>
              <p className="text-xs text-gray-400 mt-2">Supports PDF, DOCX, TXT</p>
            </div>

            <div className="mt-4 flex gap-3 justify-end">
              <button
                onClick={() => setShowUpload(false)}
                className="px-4 py-2 text-sm text-gray-600 hover:text-gray-900 transition"
              >
                Cancel
              </button>
              <button className="px-4 py-2 bg-teal-600 text-white text-sm font-medium rounded-lg hover:bg-teal-700 transition">
                Upload & Extract Criteria
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
