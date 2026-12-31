import type { FormEvent } from "react";
import type { Question } from "../../api/client";
import { DIFFICULTY_NAMES, SKILL_NAMES } from "../../api/labels";
import { QUESTION_LABELS, TEXT } from "./constants";
import { OptionList } from "./OptionList";
import type { Reply } from "./options";
import styles from "./QuestionCard.module.css";

type Props = {
  question: Question;
  reply: Reply | undefined;
  onAnswer: (answer: string) => void;
};

export function QuestionCard({ question, reply, onAnswer }: Props) {
  const label = QUESTION_LABELS[question.context];
  return (
    <article>
      <p className={`pixel ${styles.tags}`}>
        {label && <span className={styles.context}>{label}</span>}
        <span>{SKILL_NAMES[question.skill]}</span>
        <span>{DIFFICULTY_NAMES[question.difficulty]}</span>
      </p>
      <p className={styles.prompt}>{question.prompt}</p>
      {question.code && (
        <pre>
          <code>{question.code}</code>
        </pre>
      )}
      {question.options ? (
        <OptionList options={question.options} reply={reply} onAnswer={onAnswer} />
      ) : (
        <TypedAnswer locked={reply !== undefined} onAnswer={onAnswer} />
      )}
    </article>
  );
}

type TypedAnswerProps = { locked: boolean; onAnswer: (answer: string) => void };

function TypedAnswer({ locked, onAnswer }: TypedAnswerProps) {
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onAnswer(String(new FormData(event.currentTarget).get("answer") ?? ""));
  }

  return (
    <form onSubmit={submit}>
      <label>
        {TEXT.typedAnswer}
        <textarea name="answer" rows={3} required disabled={locked} />
      </label>
      {!locked && (
        <button type="submit" className="primary">
          {TEXT.submit}
        </button>
      )}
    </form>
  );
}
