import { PLACES, TEXT } from "./constants";
import { Hotspot, type Sign } from "./Hotspot";
import { KingdomScene } from "./KingdomScene";
import type { Place } from "./layouts";
import { placeBuilding } from "./terrain";

type Props = { signs: Partial<Record<Place, Sign>>; onVisit: (place: Place) => void };

export function KingdomMap({ signs, onVisit }: Props) {
  return (
    <section aria-label={TEXT.map}>
      <KingdomScene>
        {({ spots }) =>
          PLACES.map((place) => (
            <Hotspot
              key={place}
              place={place}
              sign={signs[place] ?? {}}
              building={placeBuilding(place, signs[place]?.level ?? 1, spots[place])}
              onVisit={() => onVisit(place)}
            />
          ))
        }
      </KingdomScene>
    </section>
  );
}
