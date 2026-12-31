import Link from "next/link";
import { usePathname } from "next/navigation";
import { Sprite } from "../components/Sprite";
import { useReviews } from "../features/reviews/useReviews";
import { DOCK, MESSAGES, ROUTES, TEXT } from "./constants";
import styles from "./Dock.module.css";

export function Dock() {
  const pathname = usePathname();
  const dueCount = useReviews().data?.due_count ?? 0;
  return (
    <nav className={styles.dock} aria-label={TEXT.dock}>
      {DOCK.map(({ route, label, sprite }) => (
        <Link
          key={route}
          href={route}
          className={styles.item}
          aria-current={pathname === route ? "page" : undefined}
        >
          <Sprite name={sprite} className={styles.icon} />
          {label}
          {route === ROUTES.notebook && dueCount > 0 && (
            <span className={styles.badge} role="img" aria-label={MESSAGES.due(dueCount)}>
              {dueCount}
            </span>
          )}
        </Link>
      ))}
    </nav>
  );
}
