import type { Kingdom } from "../../api/client";

const HOUR_MS = 3_600_000;

/** Chỉ để hiển thị. Số vàng thật do server tính. */
export function goldAt(kingdom: Kingdom, elapsedMs: number): number {
  const earned = (kingdom.gold_rate_per_hour * Math.max(0, elapsedMs)) / HOUR_MS;
  return Math.floor(Math.min(kingdom.gold_capacity, kingdom.gold + earned));
}
