import type { FormEvent } from "react";
import type { Question } from "../../api/client";
import { DIFFICULTY_NAMES, SKILL_NAMES } from "../../api/labels";
import { QUESTION_LABELS, TEXT } from "./constants";

type Props = {
  question: Question;
  locked: boolean;
  onAnswer: (answer: string) => void;
};

export function QuestionCard({ question, locked, onAnswer }: Props) {
  return (
    <article>
      <p className="meta">
        {QUESTION_LABELS[question.context]}
        {SKILL_NAMES[question.skill]} · {DIFFICULTY_NAMES[question.difficulty]}
      </p>
      <p>{question.prompt}</p>
      {question.code && (
        <pre>
          <code>{question.code}</code>
        </pre>
      )}
      {question.options ? (
        <div className="options">
          {question.options.map((option) => (
            <button key={option} type="button" disabled={locked} onClick={() => onAnswer(option)}>
              {option}
            </button>
          ))}
        </div>
      ) : (
        <TypedAnswer locked={locked} onAnswer={onAnswer} />
      )}
    </article>
  );
}

function TypedAnswer({ locked, onAnswer }: Omit<Props, "question">) {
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
      <button type="submit" disabled={locked}>
        {TEXT.submit}
      </button>
    </form>
  );
}
