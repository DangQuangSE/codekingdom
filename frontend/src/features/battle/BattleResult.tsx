import type { AnswerResult, Battle } from "../../api/client";
import { SKILL_NAMES } from "../../api/labels";
import { MESSAGES, TEXT, VERDICTS } from "./constants";
import { describeVictory } from "./reward";

type Props = { battle: Battle; lastAnswer: AnswerResult | undefined };

export function BattleResult({ battle, lastAnswer }: Props) {
  return (
    <>
      <div role="status">
        <p>
          <strong>{VERDICTS[battle.status]}</strong>
        </p>
        {battle.status === "won" && lastAnswer && <p>{describeVictory(lastAnswer)}</p>}
        {battle.skill_to_review && <p>{MESSAGES.review(SKILL_NAMES[battle.skill_to_review])}</p>}
      </div>
      {battle.scores.length > 0 && (
        <>
          <h3>{TEXT.scores}</h3>
          <ul className="card-list">
            {battle.scores.map(({ skill, correct, total }) => (
              <li key={skill}>
                <strong>{SKILL_NAMES[skill]}</strong>
                <span>{MESSAGES.score(correct, total)}</span>
              </li>
            ))}
          </ul>
        </>
      )}
    </>
  );
}
