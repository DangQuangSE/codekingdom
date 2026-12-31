import type { Notebook, Review } from "../../api/client";
import { DIFFICULTY_NAMES, SKILL_NAMES } from "../../api/labels";
import { TEXT } from "./constants";
import { describeDue, describeNotebook } from "./schedule";
import { useReviews } from "./useReviews";

export function ReviewPanel() {
  const reviews = useReviews();
  return (
    <section className="panel">
      <h2>{TEXT.title}</h2>
      {reviews.isPending && <p>{TEXT.loading}</p>}
      {reviews.error && <p role="alert">{reviews.error.message}</p>}
      {reviews.data && <NotebookView notebook={reviews.data} />}
    </section>
  );
}

function NotebookView({ notebook }: { notebook: Notebook }) {
  if (notebook.open_count === 0) return <p>{TEXT.empty}</p>;
  return (
    <>
      <p className="meta">
        {describeNotebook(notebook)} {notebook.due_count > 0 && TEXT.dueHint}
      </p>
      <ul className="card-list">
        {notebook.reviews.map((review) => (
          <ReviewItem key={review.id} review={review} total={notebook.reviews_to_patch} />
        ))}
      </ul>
    </>
  );
}

function ReviewItem({ review, total }: { review: Review; total: number }) {
  return (
    <li>
      <strong>
        {SKILL_NAMES[review.skill]} · {DIFFICULTY_NAMES[review.difficulty]}
      </strong>
      <span>
        {describeDue(review)} · {TEXT.passed} {review.passed}/{total}
      </span>
      <details>
        <summary>{TEXT.showPrompt}</summary>
        <p>{review.prompt}</p>
        {review.code && (
          <pre>
            <code>{review.code}</code>
          </pre>
        )}
      </details>
    </li>
  );
}
