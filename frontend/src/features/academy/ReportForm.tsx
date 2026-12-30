import { type FormEvent, useState } from "react";
import { useReportQuestion } from "./useAcademy";

export function ReportForm({ attemptId }: { attemptId: string }) {
  const [isOpen, setIsOpen] = useState(false);
  const report = useReportQuestion();

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const reason = String(new FormData(event.currentTarget).get("reason") ?? "");
    report.mutate({ attemptId, reason });
  }

  if (report.isSuccess) return <p role="status">Đã gửi báo lỗi. Cảm ơn bạn!</p>;
  return (
    <>
      <button
        type="button"
        className="link"
        aria-expanded={isOpen}
        onClick={() => setIsOpen(!isOpen)}
      >
        Báo lỗi câu hỏi
      </button>
      {isOpen && (
        <form onSubmit={submit}>
          <label>
            Câu này sai ở đâu?
            <textarea name="reason" rows={2} required minLength={5} maxLength={1000} />
          </label>
          {report.error && <p role="alert">{report.error.message}</p>}
          <button type="submit" disabled={report.isPending}>
            Gửi
          </button>
        </form>
      )}
    </>
  );
}
