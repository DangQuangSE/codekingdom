import { useState } from "react";
import { Dialog } from "../../components/Dialog";
import { Sprite } from "../../components/Sprite";
import { LogInForm, RegisterForm } from "./AccountForms";
import styles from "./AccountMenu.module.css";
import { TEXT } from "./constants";
import { useLogOut, useSession } from "./useSession";

export function AccountMenu() {
  const [isOpen, setIsOpen] = useState(false);
  const session = useSession();
  const username = session.data?.username;
  return (
    <>
      <button type="button" className={styles.avatar} onClick={() => setIsOpen(true)}>
        <Sprite name="squire" />
        <span className={styles.name}>{username ?? TEXT.guestName}</span>
      </button>
      {isOpen && (
        <Dialog title={TEXT.account} closeLabel={TEXT.close} onClose={() => setIsOpen(false)}>
          {session.error && <p role="alert">{session.error.message}</p>}
          {session.isPending && <p>{TEXT.loading}</p>}
          {username === null && <GuestAccount />}
          {username && <PlayerAccount username={username} />}
        </Dialog>
      )}
    </>
  );
}

function PlayerAccount({ username }: { username: string }) {
  const logOut = useLogOut();
  return (
    <>
      <p>
        {TEXT.player} <strong>{username}</strong>
      </p>
      <button type="button" disabled={logOut.isPending} onClick={() => logOut.mutate()}>
        {TEXT.logOut}
      </button>
      {logOut.error && <p role="alert">{logOut.error.message}</p>}
    </>
  );
}

function GuestAccount() {
  const [form, setForm] = useState<"register" | "login">("register");
  return (
    <>
      <p>{TEXT.guest}</p>
      {form === "register" ? <RegisterForm /> : <LogInForm warning={TEXT.logInWarning} />}
      <button
        type="button"
        className="link"
        onClick={() => setForm(form === "register" ? "login" : "register")}
      >
        {form === "register" ? TEXT.haveAccount : TEXT.noAccount}
      </button>
    </>
  );
}
