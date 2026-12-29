import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, type Building, type Kingdom, unwrap } from "../../api/client";
import { queryKeys } from "../../api/queryKeys";

export function useKingdom() {
  return useQuery({
    queryKey: queryKeys.kingdom,
    queryFn: () => unwrap<Kingdom>(api.GET("/api/kingdom")),
  });
}

export function useUpgrade() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ name, level }: Building) =>
      unwrap<Kingdom>(
        api.POST("/api/buildings/{name}/upgrade", {
          params: { path: { name } },
          body: { from_level: level },
        }),
      ),
    onSettled: () => queryClient.invalidateQueries({ queryKey: queryKeys.kingdom }),
  });
}
