import "./styles.css";
import type { ReactNode } from "react";

export const metadata = { title: "Ambiente local · Job Discovery" };

export default function RootLayout({children}: {children: ReactNode}) {
  return <html lang="pt-BR"><body>{children}</body></html>;
}
