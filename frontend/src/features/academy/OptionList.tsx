import { useEffect } from "react";
import { OPTION_MARKS } from "./constants";
import styles from "./OptionList.module.css";
import { optionForKey, optionLetter, optionState, type Reply } from "./options";

type Props = { options: readonly string[]; reply: Reply | undefined; onAnswer: (answer: string) => void };

export function OptionList({ options, reply, onAnswer }: Props) {
  const isLocked = reply !== undefined;

  useEffect(() => {
    if (isLocked) return;
    function chooseByKey(event: KeyboardEvent) {
      const isTyping = event.target instanceof HTMLTextAreaElement || event.target instanceof HTMLInputElement;
      if (isTyping || event.ctrlKey || event.metaKey || event.altKey || event.repeat) return;
      const option = optionForKey(options, event.key);
      if (option !== undefined) onAnswer(option);
    }
    window.addEventListener("keydown", chooseByKey);
    return () => window.removeEventListener("keydown", chooseByKey);
  }, [isLocked, options, onAnswer]);

  return (
    <div className={styles.options}>
      {options.map((option, index) => {
        const state = optionState(option, reply);
        return (
          <button
            key={option}
            type="button"
            className={`${styles.option} ${styles[state]}`}
            disabled={isLocked}
            onClick={() => onAnswer(option)}
          >
            <span className={styles.letter}>{OPTION_MARKS[state] ?? optionLetter(index)}</span>
            <span className={styles.text}>{option}</span>
          </button>
        );
      })}
    </div>
  );
}
