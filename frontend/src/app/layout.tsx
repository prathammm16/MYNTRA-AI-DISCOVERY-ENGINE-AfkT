import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Myntra Pulse — AI-Powered Discovery Engine",
  description: "Public user conversation analysis identifying and validating barriers in the Myntra wishlist-to-purchase journey.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased bg-[#f5f6f8] text-[#1e2330] h-screen overflow-hidden">
        {children}
      </body>
    </html>
  );
}
