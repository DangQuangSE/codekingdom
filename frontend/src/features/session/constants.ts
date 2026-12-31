export const TEXT = {
  intro: "Dựng lại vương quốc bằng cách trả lời câu hỏi Python và SQL.",
  startGuest: "Chơi thử ngay",
  haveAccount: "Đã có tài khoản? Đăng nhập",
  username: "Tên đăng nhập",
  password: "Mật khẩu",
  register: "Tạo tài khoản",
  logIn: "Đăng nhập",
  logOut: "Đăng xuất",
  registerHint: "Tên gồm 3 đến 20 chữ không dấu, số hoặc dấu gạch dưới. Mật khẩu từ 8 ký tự. Hiện chưa có cách lấy lại mật khẩu, nên hãy nhớ kỹ.",
  loading: "Đang tải tài khoản…",
  player: "Thành Chủ",
  guest: "Đang chơi thử. Tạo tài khoản để không mất tiến độ.",
  account: "Tài khoản",
  close: "Đóng",
  guestName: "Lưu tiến độ",
  noAccount: "Chưa có tài khoản? Tạo mới",
  logInWarning: "Đăng nhập vào tài khoản khác thì tiến độ chơi thử này sẽ bị bỏ lại.",
} as const;

export const LIMITS = {
  minUsername: 3,
  maxUsername: 20,
  minPassword: 8,
  maxPassword: 128,
} as const;
