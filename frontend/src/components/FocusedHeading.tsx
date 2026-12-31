import { useEffect, useRef } from "react";

// Màn hình vừa đổi nội dung, nên đưa tiêu điểm tới đây để người dùng bàn phím không bị lạc.
export function FocusedHeading({ children }: { children: string }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => heading.current?.focus(), []);

  return (
    <h2 ref={heading} tabIndex={-1}>
      {children}
    </h2>
  );
}
