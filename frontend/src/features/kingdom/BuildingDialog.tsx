import type { Building, Kingdom } from "../../api/client";
import { BUILDING_NAMES } from "../../api/labels";
import { Dialog } from "../../components/Dialog";
import styles from "./BuildingDialog.module.css";
import { BUILDING_EFFECTS, TEXT } from "./constants";
import { UpgradeButton } from "./UpgradeButton";
import { useGold } from "./useGold";
import { useUpgrade } from "./useKingdom";

type Props = {
  building: Building;
  kingdom: Kingdom;
  loadedAt: number;
  onStudy: () => void;
  onChallenge: () => void;
  onClose: () => void;
};

export function BuildingDialog({ building, kingdom, loadedAt, ...actions }: Props) {
  const gold = useGold(kingdom, loadedAt);
  const upgrade = useUpgrade();
  return (
    <Dialog title={BUILDING_NAMES[building.name]} closeLabel={TEXT.close} onClose={actions.onClose}>
      <p className={styles.level}>
        {TEXT.level} {building.level}
      </p>
      <p>{BUILDING_EFFECTS[building.name]}</p>
      <Benefit name={building.name} kingdom={kingdom} />
      {upgrade.error && <p role="alert">{upgrade.error.message}</p>}
      <div className="actions">
        {building.name === "academy" && (
          <button type="button" className="primary" onClick={actions.onStudy}>
            {TEXT.study}
          </button>
        )}
        {/* Nâng xong thì đóng lại để người chơi thấy công trình mới trên bản đồ. */}
        <UpgradeButton
          building={building}
          gold={gold}
          hasOpenChallenge={kingdom.has_open_challenge}
          isPending={upgrade.isPending}
          onUpgrade={() => upgrade.mutate(building, { onSuccess: actions.onClose })}
          onChallenge={actions.onChallenge}
        />
      </div>
    </Dialog>
  );
}

type Rates = Pick<Kingdom, "gold_rate_per_hour" | "gold_capacity">;

function Benefit({ name, kingdom }: { name: Building["name"]; kingdom: Rates }) {
  if (name === "town_hall") return null;
  const [label, amount] =
    name === "academy"
      ? [TEXT.rate, kingdom.gold_rate_per_hour]
      : [TEXT.capacity, kingdom.gold_capacity];
  return (
    <p className={styles.benefit}>
      {label}: <strong>{amount}</strong>
    </p>
  );
}
