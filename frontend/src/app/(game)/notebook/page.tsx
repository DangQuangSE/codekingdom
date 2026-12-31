"use client";

import { useRouter } from "next/navigation";
import { NotebookScreen } from "../../../features/reviews/NotebookScreen";
import { ROUTES } from "../../constants";

export default function Page() {
  const router = useRouter();
  return <NotebookScreen onStudy={() => router.push(ROUTES.academy)} />;
}
