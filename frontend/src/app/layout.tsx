import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "rPPG Wellness",
  description: "Webcam-based wellness vitals estimate",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
