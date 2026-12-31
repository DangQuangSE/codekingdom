"use client";

import { type ReactNode, useEffect, useState } from "react";
import { STARTING_TEXT } from "./constants";

/** Đợi API giả sẵn sàng rồi mới hiện game, để request đầu tiên không lọt ra backend thật. */
export function MockGate({ children }: { children: ReactNode }) {
  const [ready, setReady] = useState(false);

  useEffect(() => {
    // Điều kiện này giúp bundler bỏ MSW khỏi bản server, nơi `msw/browser` không tồn tại.
    if (typeof window === "undefined") return;
    let active = true;
    void import("./worker")
      .then(({ startWorker }) => startWorker())
      .then(() => active && setReady(true));
    return () => {
      active = false;
    };
  }, []);

  return ready ? children : <p>{STARTING_TEXT}</p>;
}
