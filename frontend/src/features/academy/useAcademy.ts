import { useMutation, useQueryClient } from "@tanstack/react-query";
import { type AnswerResult, api, type ChallengeTurn, type Question, unwrap } from "../../api/client";
import { queryKeys } from "../../api/queryKeys";

export function useNextQuestion() {
  return useMutation({
    mutationFn: () => unwrap<Question>(api.POST("/api/questions/next")),
  });
}

/** Mở thử thách mới, hoặc lấy câu tiếp theo của thử thách đang dở. */
export function useChallengeTurn() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (townHallLevel: number) =>
      unwrap<ChallengeTurn>(api.POST("/api/challenges", { body: { from_level: townHallLevel } })),
    onSettled: () => queryClient.invalidateQueries({ queryKey: queryKeys.kingdom }),
  });
}

export function useAnswer() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ attemptId, answer }: { attemptId: string; answer: string }) =>
      unwrap<AnswerResult>(
        api.POST("/api/attempts/{attempt_id}/answer", {
          params: { path: { attempt_id: attemptId } },
          body: { answer },
        }),
      ),
    onSuccess: () =>
      Promise.all([
        queryClient.invalidateQueries({ queryKey: queryKeys.kingdom }),
        queryClient.invalidateQueries({ queryKey: queryKeys.skills }),
      ]),
  });
}

export function useReportQuestion() {
  return useMutation({
    mutationFn: ({ attemptId, reason }: { attemptId: string; reason: string }) =>
      unwrap(
        api.POST("/api/attempts/{attempt_id}/report", {
          params: { path: { attempt_id: attemptId } },
          body: { reason },
        }),
      ),
  });
}
