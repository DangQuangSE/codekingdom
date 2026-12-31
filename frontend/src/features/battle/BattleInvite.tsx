import { TEXT } from "./constants";

export function BattleInvite({ onEnter }: { onEnter: () => void }) {
  return (
    <section className="panel">
      <h2>{TEXT.title}</h2>
      <p>{TEXT.invite}</p>
      <button type="button" onClick={onEnter}>
        {TEXT.enter}
      </button>
    </section>
  );
}
