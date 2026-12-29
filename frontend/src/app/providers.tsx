"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { type ReactNode, useState } from "react";
import { shouldRetry } from "../api/client";
import { MockGate } from "../mocks/MockGate";

const mocksEnabled = process.env.NEXT_PUBLIC_USE_MOCKS === "true";

export function Providers({ children }: { children: ReactNode }) {
  const [queryClient] = useState(
    () => new QueryClient({ defaultOptions: { queries: { retry: shouldRetry } } }),
  );
  return (
    <QueryClientProvider client={queryClient}>
      {mocksEnabled ? <MockGate>{children}</MockGate> : children}
    </QueryClientProvider>
  );
}
