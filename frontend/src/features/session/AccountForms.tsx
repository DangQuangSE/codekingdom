import { TEXT } from "./constants";
import { CredentialsForm } from "./CredentialsForm";
import { useLogIn, useRegister } from "./useSession";

export function RegisterForm() {
  const register = useRegister();
  return (
    <CredentialsForm
      submitLabel={TEXT.register}
      passwordAutoComplete="new-password"
      request={register}
    >
      <p className="meta">{TEXT.registerHint}</p>
    </CredentialsForm>
  );
}

export function LogInForm({ warning }: { warning?: string }) {
  const logIn = useLogIn();
  return (
    <CredentialsForm
      submitLabel={TEXT.logIn}
      passwordAutoComplete="current-password"
      request={logIn}
    >
      {warning && <p>{warning}</p>}
    </CredentialsForm>
  );
}
