import { useMutation, useQueryClient } from "@tanstack/react-query";
import { type AnswerResult, api, type Question, unwrap } from "../../api/client";
import { queryKeys } from "../../api/queryKeys";

export function useNextQuestion() {
  return useMutation({
    mutationFn: () => unwrap<Question>(api.POST("/api/questions/next")),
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
    onSuccess: () => queryClient.invalidateQueries({ queryKey: queryKeys.kingdom }),
  });
}
