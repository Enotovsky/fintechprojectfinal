import "./globals.css";

import type { Metadata } from "next";
import { ReactNode } from "react";

import { AppProviders } from "@/components/app-providers";

export const metadata: Metadata = {
  title: "Credit Scoring Platform",
  description: "Credit Scoring and Credit Risk Prediction MVP",
};

interface RootLayoutProps {
  children: ReactNode;
}

export default function RootLayout({ children }: RootLayoutProps) {
  return (
    <html lang="en">
      <body>
        <AppProviders>{children}</AppProviders>
      </body>
    </html>
  );
}
