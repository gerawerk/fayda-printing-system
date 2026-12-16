import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Fayda Authorized PDF-to-CR80 Printing System",
  description:
    "Authorized e-Fayda PDF inspection, validation, and CR80 printing workflow.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
