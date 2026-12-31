import type { Building } from "../../api/client";
import { upgradeState } from "./upgradeState";

type Props = {
  building: Building;
  gold: number;
  hasOpenChallenge: boolean;
  isPending: boolean;
  onUpgrade: () => void;
  onChallenge: () => void;
};

export function UpgradeButton({ building, gold, hasOpenChallenge, isPending, ...actions }: Props) {
  const state = upgradeState({ building, gold, hasOpenChallenge });
  return (
    <button
      type="button"
      className="primary"
      disabled={isPending || state.status === "blocked"}
      onClick={building.name === "town_hall" ? actions.onChallenge : actions.onUpgrade}
    >
      {state.label}
    </button>
  );
}
