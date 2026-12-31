import { Actor } from "../../components/Actor";
import { Room } from "../../components/Room";
import { CLASSROOM, ORACLE_SPOT, STUDENTS } from "./classroom";
import { ORACLE_LINES } from "./constants";
import type { Mood } from "./mood";
import styles from "./OracleStage.module.css";

/** The Oracle đứng lớp và phản ứng theo diễn biến. */
export function OracleStage({ mood }: { mood: Mood }) {
  return (
    <Room scene={CLASSROOM} className={styles.classroom}>
      {STUDENTS.map(({ name, x, y }) => (
        <Actor key={`${x}-${y}`} name={name} x={x} y={y} className={styles.student} />
      ))}
      <Actor key={mood} name="wizard" {...ORACLE_SPOT} className={styles[mood]} />
      <p className={`pixel ${styles.speech}`}>{ORACLE_LINES[mood]}</p>
    </Room>
  );
}
