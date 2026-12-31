import type { Metadata } from "next";
import { Be_Vietnam_Pro, VT323 } from "next/font/google";
import type { ReactNode } from "react";
import { TEXT } from "./constants";
import "./globals.css";
import { Providers } from "./providers";

const bodyFont = Be_Vietnam_Pro({
  weight: ["400", "600"],
  subsets: ["latin", "vietnamese"],
  variable: "--font-body",
});
const pixelFont = VT323({
  weight: "400",
  subsets: ["latin", "vietnamese"],
  variable: "--font-pixel",
});

export const metadata: Metadata = {
  title: TEXT.title,
  description: TEXT.description,
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="vi" className={`${bodyFont.variable} ${pixelFont.variable}`}>
      <body>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
