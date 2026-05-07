import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "TenderIQ - AI-Powered Tender Evaluation",
  description:
    "AI-Based Tender Evaluation and Eligibility Analysis for Government Procurement",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gray-50 font-sans">{children}</body>
    </html>
  );
}
