import { type FormEvent, useState } from "react";
import { REPORT_LENGTH, TEXT } from "./constants";
import { useReportQuestion } from "./useAcademy";

export function ReportForm({ attemptId }: { attemptId: string }) {
  const [isOpen, setIsOpen] = useState(false);
  const report = useReportQuestion();

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const reason = String(new FormData(event.currentTarget).get("reason") ?? "");
    report.mutate({ attemptId, reason });
  }

  if (report.isSuccess) return <p role="status">{TEXT.reportSent}</p>;
  return (
    <>
      <button
        type="button"
        className="link"
        aria-expanded={isOpen}
        onClick={() => setIsOpen(!isOpen)}
      >
        {TEXT.report}
      </button>
      {isOpen && (
        <form onSubmit={submit}>
          <label>
            {TEXT.reportReason}
            <textarea name="reason" rows={2} required minLength={REPORT_LENGTH.min} maxLength={REPORT_LENGTH.max} />
          </label>
          {report.error && <p role="alert">{report.error.message}</p>}
          <button type="submit" disabled={report.isPending}>
            {TEXT.sendReport}
          </button>
        </form>
      )}
    </>
  );
}
