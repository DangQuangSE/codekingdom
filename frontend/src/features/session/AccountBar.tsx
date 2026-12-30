import { useState } from "react";
import { LogInForm, RegisterForm } from "./AccountForms";
import { TEXT } from "./constants";
import { useLogOut, useSession } from "./useSession";

export function AccountBar() {
  const session = useSession();

  if (session.error) return <p role="alert">{session.error.message}</p>;
  if (!session.data) return <p className="meta">{TEXT.loading}</p>;
  if (session.data.username === null) return <GuestBar />;
  return <PlayerBar username={session.data.username} />;
}

function PlayerBar({ username }: { username: string }) {
  const logOut = useLogOut();
  return (
    <div className="account">
      <span>
        {TEXT.player} <strong>{username}</strong>
      </span>
      <button type="button" disabled={logOut.isPending} onClick={() => logOut.mutate()}>
        {TEXT.logOut}
      </button>
      {logOut.error && <p role="alert">{logOut.error.message}</p>}
    </div>
  );
}

function GuestBar() {
  const [openForm, setOpenForm] = useState<"register" | "login" | null>(null);

  function toggle(form: "register" | "login") {
    setOpenForm(openForm === form ? null : form);
  }

  return (
    <div className="account">
      <span className="meta">{TEXT.guest}</span>
      <div className="actions">
        <button
          type="button"
          aria-expanded={openForm === "register"}
          onClick={() => toggle("register")}
        >
          {TEXT.saveProgress}
        </button>
        <button
          type="button"
          className="link"
          aria-expanded={openForm === "login"}
          onClick={() => toggle("login")}
        >
          {TEXT.logIn}
        </button>
      </div>
      {openForm === "register" && <RegisterForm />}
      {openForm === "login" && (
        <LogInForm warning={TEXT.logInWarning} />
      )}
    </div>
  );
}
