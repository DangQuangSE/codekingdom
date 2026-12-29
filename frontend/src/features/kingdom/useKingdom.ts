import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, type Building, type Kingdom, unwrap } from "../../api/client";

export const kingdomKey = ["kingdom"];

export function useKingdom() {
  return useQuery({
    queryKey: kingdomKey,
    queryFn: () => unwrap<Kingdom>(api.GET("/api/kingdom")),
  });
}

export function useStartGuest() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => unwrap(api.POST("/api/session/guest")),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: kingdomKey }),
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
    onSettled: () => queryClient.invalidateQueries({ queryKey: kingdomKey }),
  });
}
