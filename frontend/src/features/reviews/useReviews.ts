import { useQuery } from "@tanstack/react-query";
import { api, type Notebook, unwrap } from "../../api/client";
import { queryKeys } from "../../api/queryKeys";

export function useReviews() {
  return useQuery({
    queryKey: queryKeys.reviews,
    queryFn: () => unwrap<Notebook>(api.GET("/api/reviews")),
  });
}
