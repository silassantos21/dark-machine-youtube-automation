import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Dark Machine",
  description: "Gerador automatizado de vídeos \"dark\" narrados para YouTube, operado por agentes de IA.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="pt-BR">
      <body className="min-h-screen bg-neutral-950 text-neutral-100">{children}</body>
    </html>
  );
}
