"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import {
  IconDashboard,
  IconDocument,
  IconUsers,
  IconCheckCircle,
  IconSearch,
  IconChart,
  IconClipboard,
  IconTrendUp,
  IconTrophy,
  IconSettings,
} from "@/components/icons";

const navItems = [
  { href: "/operator/dashboard", label: "Dashboard", icon: IconDashboard },
  { href: "/operator/tenders", label: "Tenders", icon: IconDocument },
  { href: "/operator/evaluations", label: "Evaluations", icon: IconCheckCircle },
  { href: "/operator/reviews", label: "Review Queue", icon: IconSearch },
  { href: "/operator/reports", label: "Reports", icon: IconChart },
  { href: "/operator/audit", label: "Audit Trail", icon: IconClipboard },
  { divider: true },
  { href: "/operator/analytics", label: "Analytics", icon: IconTrendUp, demo: true },
  { href: "/operator/contractors", label: "Contractor Scores", icon: IconTrophy, demo: true },
  { href: "/operator/settings", label: "Settings", icon: IconSettings },
];

export function OperatorSidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-64 bg-white border-r border-gray-100 h-screen sticky top-0 flex flex-col">
      {/* Logo */}
      <div className="h-16 px-6 flex items-center border-b border-gray-100">
        <div className="w-7 h-7 bg-teal-600 rounded-lg flex items-center justify-center mr-2">
          <span className="text-white font-bold text-xs">TQ</span>
        </div>
        <span className="font-semibold text-gray-900">TenderIQ</span>
        <span className="ml-2 px-1.5 py-0.5 bg-teal-50 text-teal-700 text-[10px] font-medium rounded">
          Operator
        </span>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navItems.map((item, i) => {
          if ("divider" in item) {
            return <div key={i} className="my-3 border-t border-gray-100" />;
          }

          const isActive = pathname === item.href || pathname?.startsWith(item.href + "/");
          const Icon = item.icon!;

          return (
            <Link
              key={item.href}
              href={item.href!}
              className={cn(
                "flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition",
                isActive
                  ? "bg-teal-50 text-teal-700 font-medium"
                  : "text-gray-600 hover:bg-gray-50 hover:text-gray-900"
              )}
            >
              <Icon size={18} className={isActive ? "text-teal-600" : "text-gray-400"} />
              <span>{item.label}</span>
              {"demo" in item && item.demo && (
                <span className="ml-auto px-1.5 py-0.5 bg-gray-100 text-gray-500 text-[9px] font-medium rounded">
                  DEMO
                </span>
              )}
            </Link>
          );
        })}
      </nav>

      {/* System Status */}
      <div className="px-4 py-3 border-t border-gray-100">
        <div className="text-[10px] font-medium text-gray-400 uppercase tracking-wider mb-2">
          System Status
        </div>
        <div className="space-y-1.5">
          <div className="flex items-center gap-2 text-xs text-gray-600">
            <span className="w-1.5 h-1.5 bg-green-500 rounded-full" />
            Pipeline: Active
          </div>
          <div className="flex items-center gap-2 text-xs text-gray-600">
            <span className="w-1.5 h-1.5 bg-green-500 rounded-full" />
            Models: Healthy
          </div>
          <div className="flex items-center gap-2 text-xs text-gray-600">
            <span className="w-1.5 h-1.5 bg-amber-500 rounded-full" />
            Queue: 2 pending
          </div>
        </div>
      </div>
    </aside>
  );
}
