import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api, unwrap } from "../../api/client";
import { queryKeys } from "../../api/queryKeys";

export function useStartGuest() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => unwrap(api.POST("/api/session/guest")),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: queryKeys.kingdom }),
  });
}
