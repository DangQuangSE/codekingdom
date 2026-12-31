import { useState } from "react";

/** Lần thay đổi gần nhất của một con số. `count` dùng làm `key` để chạy lại hiệu ứng. */
export function useChange(value: number): { delta: number; count: number } {
  const [seen, setSeen] = useState({ value, delta: 0, count: 0 });
  if (seen.value !== value) {
    setSeen({ value, delta: value - seen.value, count: seen.count + 1 });
  }
  return seen;
}
