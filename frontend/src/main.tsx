import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { ApiError } from "./api/client";
import { App } from "./App";
import "./styles.css";

if (import.meta.env.DEV && import.meta.env.MODE === "mock") {
  const { worker } = await import("./mocks/worker");
  await worker.start({ onUnhandledFrame: "bypass" });
}

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      // Lỗi có chủ đích từ server (401, 409...) thì thử lại cũng vô ích.
      retry: (count, error) => !(error instanceof ApiError && error.status < 500) && count < 2,
    },
  },
});

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <App />
    </QueryClientProvider>
  </StrictMode>,
);
