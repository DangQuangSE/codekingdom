import { useState } from "react";
import { LogInForm } from "./AccountForms";
import { TEXT } from "./constants";
import { useStartGuest } from "./useSession";

export function StartPanel() {
  const startGuest = useStartGuest();
  const [isLoggingIn, setIsLoggingIn] = useState(false);

  return (
    <section className="panel">
      <p>{TEXT.intro}</p>
      <button
        type="button"
        className="primary"
        disabled={startGuest.isPending}
        onClick={() => startGuest.mutate()}
      >
        {TEXT.startGuest}
      </button>
      {startGuest.error && <p role="alert">{startGuest.error.message}</p>}
      <button
        type="button"
        className="link"
        aria-expanded={isLoggingIn}
        onClick={() => setIsLoggingIn(!isLoggingIn)}
      >
        {TEXT.haveAccount}
      </button>
      {isLoggingIn && <LogInForm />}
    </section>
  );
}
