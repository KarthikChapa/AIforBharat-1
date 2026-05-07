"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import {
  IconDashboard,
  IconDocument,
  IconUpload,
  IconChart,
  IconBell,
  IconUser,
} from "@/components/icons";

const navItems = [
  { href: "/contractor/dashboard", label: "My Dashboard", icon: IconDashboard },
  { href: "/contractor/tenders", label: "Available Tenders", icon: IconDocument },
  { href: "/contractor/submissions", label: "My Submissions", icon: IconUpload },
  { href: "/contractor/performance", label: "My Performance", icon: IconChart },
  { href: "/contractor/notifications", label: "Notifications", icon: IconBell },
  { href: "/contractor/profile", label: "Profile", icon: IconUser },
];

export function ContractorSidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-60 bg-white border-r border-gray-100 h-screen sticky top-0 flex flex-col">
      {/* Logo */}
      <div className="h-16 px-5 flex items-center border-b border-gray-100">
        <div className="w-7 h-7 bg-slate-700 rounded-lg flex items-center justify-center mr-2">
          <span className="text-white font-bold text-xs">TQ</span>
        </div>
        <span className="font-semibold text-gray-900">TenderIQ</span>
        <span className="ml-2 px-1.5 py-0.5 bg-slate-100 text-slate-600 text-[10px] font-medium rounded">
          Contractor
        </span>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map((item) => {
          const isActive = pathname === item.href || pathname?.startsWith(item.href + "/");
          const Icon = item.icon;

          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition",
                isActive
                  ? "bg-slate-100 text-slate-900 font-medium"
                  : "text-gray-600 hover:bg-gray-50 hover:text-gray-900"
              )}
            >
              <Icon size={18} className={isActive ? "text-slate-700" : "text-gray-400"} />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
