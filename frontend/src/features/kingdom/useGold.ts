import { useEffect, useState } from "react";
import type { Kingdom } from "../../api/client";
import { TICK_MS } from "./constants";
import { goldAt } from "./gold";

/** Vàng hiển thị, tăng dần theo giây giữa hai lần tải từ server. */
export function useGold(kingdom: Kingdom, loadedAt: number): number {
  const [now, setNow] = useState(Date.now);

  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), TICK_MS);
    return () => clearInterval(timer);
  }, []);

  return goldAt(kingdom, now - loadedAt);
}
