import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Athlord — Research Driven Sports Intelligence",
  description:
    "A Scientific Sports Intelligence Platform that explains why an athlete performs an action.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
