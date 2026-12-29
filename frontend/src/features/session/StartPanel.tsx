import { useStartGuest } from "./useStartGuest";

export function StartPanel() {
  const startGuest = useStartGuest();

  return (
    <section className="panel">
      <p>Dựng lại vương quốc bằng cách trả lời câu hỏi Python và SQL.</p>
      <button
        type="button"
        className="primary"
        disabled={startGuest.isPending}
        onClick={() => startGuest.mutate()}
      >
        Chơi thử ngay
      </button>
      {startGuest.error && <p role="alert">{startGuest.error.message}</p>}
    </section>
  );
}
