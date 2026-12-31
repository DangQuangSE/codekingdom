"use client";

import { useRouter } from "next/navigation";
import { TrialScreen } from "../../../features/academy/TrialScreen";
import { useKingdom } from "../../../features/kingdom/useKingdom";
import { ROUTES } from "../../constants";

export default function Page() {
  const router = useRouter();
  const townHall = useKingdom().data?.buildings.find(({ name }) => name === "town_hall");
  if (!townHall) return null;
  return (
    <TrialScreen townHallLevel={townHall.level} onLeave={() => router.push(ROUTES.kingdom)} />
  );
}
