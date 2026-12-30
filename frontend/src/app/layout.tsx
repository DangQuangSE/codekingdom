import type { Metadata } from "next";
import type { ReactNode } from "react";
import { TEXT } from "./constants";
import "./globals.css";
import { Providers } from "./providers";

export const metadata: Metadata = {
  title: TEXT.title,
  description: TEXT.description,
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="vi">
      <body>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
