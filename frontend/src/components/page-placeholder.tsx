/**
 * Placeholder component for pages that are visible in navigation
 * but not yet fully operational. Shows a professional "coming soon"
 * state rather than a 404.
 */

interface PagePlaceholderProps {
  title: string;
  description: string;
  type?: "coming_soon" | "restricted" | "demo";
}

export function PagePlaceholder({ title, description, type = "coming_soon" }: PagePlaceholderProps) {
  const config = {
    coming_soon: {
      badge: "Coming Soon",
      badgeColor: "bg-amber-50 text-amber-700 border-amber-200",
      icon: (
        <svg width={48} height={48} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1} strokeLinecap="round" strokeLinejoin="round" className="text-gray-300">
          <circle cx="12" cy="12" r="10" />
          <polyline points="12,6 12,12 16,14" />
        </svg>
      ),
      message: "This feature is under development and will be available in the next release.",
    },
    restricted: {
      badge: "Access Restricted",
      badgeColor: "bg-red-50 text-red-700 border-red-200",
      icon: (
        <svg width={48} height={48} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1} strokeLinecap="round" strokeLinejoin="round" className="text-gray-300">
          <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
          <path d="M7 11V7a5 5 0 0110 0v4" />
        </svg>
      ),
      message: "You do not have permission to access this page. Please contact your administrator.",
    },
    demo: {
      badge: "Demo Only",
      badgeColor: "bg-indigo-50 text-indigo-700 border-indigo-200",
      icon: (
        <svg width={48} height={48} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1} strokeLinecap="round" strokeLinejoin="round" className="text-gray-300">
          <polygon points="12,2 15.09,8.26 22,9.27 17,14.14 18.18,21.02 12,17.77 5.82,21.02 7,14.14 2,9.27 8.91,8.26" />
        </svg>
      ),
      message: "This page displays demonstration data. Full functionality will be available in production.",
    },
  };

  const { badge, badgeColor, icon, message } = config[type];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">{title}</h1>
        <p className="text-sm text-gray-500 mt-1">{description}</p>
      </div>

      <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-12 text-center">
        <div className="flex justify-center mb-4">
          {icon}
        </div>
        <span className={`inline-flex px-2.5 py-1 rounded-full text-xs font-medium border ${badgeColor} mb-3`}>
          {badge}
        </span>
        <p className="text-sm text-gray-500 max-w-md mx-auto">
          {message}
        </p>
      </div>
    </div>
  );
}
