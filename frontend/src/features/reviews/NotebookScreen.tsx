import type { Notebook } from "../../api/client";
import { FocusedHeading } from "../../components/FocusedHeading";
import { Sprite } from "../../components/Sprite";
import { BugCard } from "./BugCard";
import { TEXT } from "./constants";
import styles from "./NotebookScreen.module.css";
import { describeNotebook } from "./schedule";
import { useReviews } from "./useReviews";

export function NotebookScreen({ onStudy }: { onStudy: () => void }) {
  const reviews = useReviews();
  return (
    <section className={`desk panel ${styles.book}`}>
      <header className={styles.cover}>
        <Sprite name="spider" className={styles.bug} />
        <FocusedHeading>{TEXT.title}</FocusedHeading>
        <Sprite name="bat" className={styles.bug} />
      </header>
      {reviews.isPending && <p>{TEXT.loading}</p>}
      {reviews.error && <p role="alert">{reviews.error.message}</p>}
      {reviews.data && <NotebookView notebook={reviews.data} onStudy={onStudy} />}
    </section>
  );
}

function NotebookView({ notebook, onStudy }: { notebook: Notebook; onStudy: () => void }) {
  const hasDue = notebook.due_count > 0;
  if (notebook.open_count === 0) return <p className={styles.empty}>{TEXT.empty}</p>;
  return (
    <>
      <p>
        {describeNotebook(notebook)} {hasDue && TEXT.dueHint}
      </p>
      {hasDue && (
        <button type="button" className="primary" onClick={onStudy}>
          {TEXT.study}
        </button>
      )}
      <ul className={styles.pages}>
        {notebook.reviews.map((review) => (
          <BugCard key={review.id} review={review} total={notebook.reviews_to_patch} />
        ))}
      </ul>
    </>
  );
}
