import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, type Battle, type Question, unwrap } from "../../api/client";
import { queryKeys } from "../../api/queryKeys";
import { POLL_MS } from "./constants";

export function useStartBattle() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => unwrap<Battle>(api.POST("/api/battles")),
    onSuccess: (battle) => queryClient.setQueryData([...queryKeys.battle, battle.id], battle),
  });
}

export function useBattle(battleId: string | undefined) {
  return useQuery({
    queryKey: [...queryKeys.battle, battleId],
    queryFn: () =>
      unwrap<Battle>(
        api.GET("/api/battles/{battle_id}", { params: { path: { battle_id: battleId ?? "" } } }),
      ),
    enabled: battleId !== undefined,
    refetchInterval: ({ state }) => (state.data?.status === "open" ? POLL_MS : false),
  });
}

export function useBattleQuestion() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (battleId: string) =>
      unwrap<Question>(
        api.POST("/api/battles/{battle_id}/questions/next", {
          params: { path: { battle_id: battleId } },
        }),
      ),
    // Bị từ chối nghĩa là trận vừa kết thúc, nên phải xem lại trạng thái.
    onError: () => queryClient.invalidateQueries({ queryKey: queryKeys.battle }),
  });
}
