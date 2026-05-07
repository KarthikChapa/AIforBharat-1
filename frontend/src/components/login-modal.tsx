"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/stores/auth-store";

interface LoginModalProps {
  onClose: () => void;
}

export function LoginModal({ onClose }: LoginModalProps) {
  const [activeTab, setActiveTab] = useState<"operator" | "contractor">("operator");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const router = useRouter();
  const login = useAuthStore((s) => s.login);

  const demoCredentials = {
    operator: { email: "officer@crpf.gov.in", password: "demo1234" },
    contractor: { email: "rajendra@constructions.co.in", password: "demo1234" },
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    await login(activeTab, email || demoCredentials[activeTab].email, password);

    setLoading(false);
    onClose();
    router.push(activeTab === "operator" ? "/operator/dashboard" : "/contractor/dashboard");
  };

  const fillDemo = () => {
    setEmail(demoCredentials[activeTab].email);
    setPassword(demoCredentials[activeTab].password);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/40 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Modal */}
      <div className="relative bg-white rounded-2xl shadow-2xl w-full max-w-md mx-4 overflow-hidden">
        {/* Tabs */}
        <div className="flex border-b border-gray-100">
          <button
            onClick={() => setActiveTab("operator")}
            className={`flex-1 py-4 text-sm font-medium transition ${
              activeTab === "operator"
                ? "text-teal-700 border-b-2 border-teal-600 bg-teal-50/50"
                : "text-gray-500 hover:text-gray-700"
            }`}
          >
            Operator Login
          </button>
          <button
            onClick={() => setActiveTab("contractor")}
            className={`flex-1 py-4 text-sm font-medium transition ${
              activeTab === "contractor"
                ? "text-slate-700 border-b-2 border-slate-600 bg-slate-50/50"
                : "text-gray-500 hover:text-gray-700"
            }`}
          >
            Contractor Login
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div className="text-center mb-4">
            <p className="text-sm text-gray-500">
              {activeTab === "operator"
                ? "For procurement officers, evaluators, and auditors"
                : "For bidders and suppliers"}
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Email
            </label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder={demoCredentials[activeTab].email}
              className="w-full px-3 py-2.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 transition"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Password
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full px-3 py-2.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 transition"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className={`w-full py-2.5 rounded-lg text-sm font-medium text-white transition shadow-sm ${
              activeTab === "operator"
                ? "bg-teal-600 hover:bg-teal-700"
                : "bg-slate-700 hover:bg-slate-800"
            } disabled:opacity-50`}
          >
            {loading ? "Signing in..." : "Sign In"}
          </button>

          {/* Demo credentials hint */}
          <div className="pt-2 border-t border-gray-100">
            <button
              type="button"
              onClick={fillDemo}
              className="w-full text-xs text-gray-400 hover:text-indigo-600 transition py-2"
            >
              Fill demo credentials →
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
