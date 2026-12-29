import { ApiError } from "./api/client";
import { AcademyPanel } from "./features/academy/AcademyPanel";
import { KingdomPanel } from "./features/kingdom/KingdomPanel";
import { useKingdom, useStartGuest } from "./features/kingdom/useKingdom";

export function App() {
  return (
    <main>
      <h1>CodeKingdom</h1>
      <Game />
    </main>
  );
}

function Game() {
  const kingdom = useKingdom();
  const startGuest = useStartGuest();

  if (kingdom.error instanceof ApiError && kingdom.error.status === 401) {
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
  if (kingdom.data) {
    return (
      <div className="layout">
        <KingdomPanel kingdom={kingdom.data} loadedAt={kingdom.dataUpdatedAt} />
        <AcademyPanel />
      </div>
    );
  }
  if (kingdom.error) return <p role="alert">{kingdom.error.message}</p>;
  return <p>Đang tải thành trì…</p>;
}
