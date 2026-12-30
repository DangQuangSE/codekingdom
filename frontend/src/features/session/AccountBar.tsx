import { useState } from "react";
import { LogInForm, RegisterForm } from "./AccountForms";
import { useLogOut, useSession } from "./useSession";

export function AccountBar() {
  const session = useSession();

  if (session.error) return <p role="alert">{session.error.message}</p>;
  if (!session.data) return <p className="meta">Đang tải tài khoản…</p>;
  if (session.data.username === null) return <GuestBar />;
  return <PlayerBar username={session.data.username} />;
}

function PlayerBar({ username }: { username: string }) {
  const logOut = useLogOut();
  return (
    <div className="account">
      <span>
        Thành Chủ <strong>{username}</strong>
      </span>
      <button type="button" disabled={logOut.isPending} onClick={() => logOut.mutate()}>
        Đăng xuất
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
      <span className="meta">Đang chơi thử. Tạo tài khoản để không mất tiến độ.</span>
      <div className="actions">
        <button
          type="button"
          aria-expanded={openForm === "register"}
          onClick={() => toggle("register")}
        >
          Lưu tiến độ
        </button>
        <button
          type="button"
          className="link"
          aria-expanded={openForm === "login"}
          onClick={() => toggle("login")}
        >
          Đăng nhập
        </button>
      </div>
      {openForm === "register" && <RegisterForm />}
      {openForm === "login" && (
        <LogInForm warning="Đăng nhập vào tài khoản khác thì tiến độ chơi thử này sẽ bị bỏ lại." />
      )}
    </div>
  );
}
