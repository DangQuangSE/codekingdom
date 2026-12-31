import type { ReactNode } from "react";
import { GameShell } from "../GameShell";

export default function GameLayout({ children }: { children: ReactNode }) {
  return <GameShell>{children}</GameShell>;
}
