import "./styles.css";
import { GeistSans } from "geist/font/sans";
import type { ReactNode } from "react";

export const metadata = { title: "Vagas · Job Discovery" };

export default function RootLayout({children}: {children: ReactNode}) {
  return <html lang="pt-BR" className={GeistSans.className}><body>{children}</body></html>;
}
