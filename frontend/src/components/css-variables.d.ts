import "react";

declare module "react" {
  /** Cho phép truyền biến CSS qua `style` mà không phải ép kiểu. */
  interface CSSProperties {
    [variable: `--${string}`]: string | number | undefined;
  }
}
