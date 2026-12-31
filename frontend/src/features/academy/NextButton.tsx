import type { ReactNode } from "react";

type Props = { isPending: boolean; onClick: () => void; children: ReactNode };

/** Nhận tiêu điểm khi hiện ra, để nhấn Enter là đi tiếp mà không phải dò lại bằng phím Tab. */
export function NextButton({ isPending, onClick, children }: Props) {
  return (
    <button type="button" className="primary" autoFocus disabled={isPending} onClick={onClick}>
      {children}
    </button>
  );
}
