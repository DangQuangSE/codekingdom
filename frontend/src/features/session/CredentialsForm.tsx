import type { FormEvent, ReactNode } from "react";
import type { Credentials } from "../../api/client";
import { LIMITS, TEXT } from "./constants";

type Props = {
  submitLabel: string;
  passwordAutoComplete: "new-password" | "current-password";
  request: { isPending: boolean; error: Error | null; mutate: (credentials: Credentials) => void };
  children?: ReactNode;
};

export function CredentialsForm({ submitLabel, passwordAutoComplete, request, children }: Props) {
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    request.mutate({
      username: String(form.get("username") ?? ""),
      password: String(form.get("password") ?? ""),
    });
  }

  return (
    <form className="credentials" onSubmit={submit}>
      {children}
      <label>
        {TEXT.username}
        <input
          name="username"
          required
          minLength={LIMITS.minUsername}
          maxLength={LIMITS.maxUsername}
          autoComplete="username"
          autoCapitalize="none"
          spellCheck={false}
        />
      </label>
      <label>
        {TEXT.password}
        <input
          name="password"
          type="password"
          required
          minLength={LIMITS.minPassword}
          maxLength={LIMITS.maxPassword}
          autoComplete={passwordAutoComplete}
        />
      </label>
      {request.error && <p role="alert">{request.error.message}</p>}
      <button type="submit" className="primary" disabled={request.isPending}>
        {submitLabel}
      </button>
    </form>
  );
}
