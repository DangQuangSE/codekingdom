import { useState } from "react";
import { LogInForm } from "./AccountForms";
import { useStartGuest } from "./useSession";

export function StartPanel() {
  const startGuest = useStartGuest();
  const [isLoggingIn, setIsLoggingIn] = useState(false);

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
      <button
        type="button"
        className="link"
        aria-expanded={isLoggingIn}
        onClick={() => setIsLoggingIn(!isLoggingIn)}
      >
        Đã có tài khoản? Đăng nhập
      </button>
      {isLoggingIn && <LogInForm />}
    </section>
  );
}
