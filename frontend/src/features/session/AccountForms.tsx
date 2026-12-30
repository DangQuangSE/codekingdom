import { CredentialsForm } from "./CredentialsForm";
import { useLogIn, useRegister } from "./useSession";

export function RegisterForm() {
  const register = useRegister();
  return (
    <CredentialsForm
      submitLabel="Tạo tài khoản"
      passwordAutoComplete="new-password"
      request={register}
    >
      <p className="meta">
        Tên gồm 3 đến 20 chữ không dấu, số hoặc dấu gạch dưới. Mật khẩu từ 8 ký tự. Hiện chưa có
        cách lấy lại mật khẩu, nên hãy nhớ kỹ.
      </p>
    </CredentialsForm>
  );
}

export function LogInForm({ warning }: { warning?: string }) {
  const logIn = useLogIn();
  return (
    <CredentialsForm
      submitLabel="Đăng nhập"
      passwordAutoComplete="current-password"
      request={logIn}
    >
      {warning && <p>{warning}</p>}
    </CredentialsForm>
  );
}
