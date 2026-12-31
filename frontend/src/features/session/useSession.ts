import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, type Credentials, type SessionInfo, unwrap } from "../../api/client";
import { queryKeys } from "../../api/queryKeys";

export function useSession() {
  return useQuery({
    queryKey: queryKeys.session,
    queryFn: () => unwrap<SessionInfo>(api.GET("/api/session")),
  });
}

/** Đổi người chơi thì xóa sạch cache, để không lộ dữ liệu của người trước. */
function useResetGame() {
  const queryClient = useQueryClient();
  return () => queryClient.resetQueries();
}

export function useStartGuest() {
  const resetGame = useResetGame();
  return useMutation({
    mutationFn: () => unwrap(api.POST("/api/session/guest")),
    onSuccess: resetGame,
  });
}

export function useRegister() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: Credentials) => unwrap(api.POST("/api/session/register", { body })),
    onSuccess: () => queryClient.invalidateQueries(),
  });
}

export function useLogIn() {
  const resetGame = useResetGame();
  return useMutation({
    mutationFn: (body: Credentials) => unwrap(api.POST("/api/session/login", { body })),
    onSuccess: resetGame,
  });
}

export function useLogOut() {
  const resetGame = useResetGame();
  return useMutation({
    mutationFn: () => unwrap(api.POST("/api/session/logout")),
    onSuccess: resetGame,
  });
}
