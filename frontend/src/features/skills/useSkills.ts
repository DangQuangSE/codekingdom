import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, type Skill, type SkillMap, unwrap } from "../../api/client";
import { queryKeys } from "../../api/queryKeys";

export function useSkills() {
  return useQuery({
    queryKey: queryKeys.skills,
    queryFn: () => unwrap<SkillMap>(api.GET("/api/skills")),
  });
}

export function useUnlockSkill() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (name: Skill["name"]) =>
      unwrap<SkillMap>(api.POST("/api/skills/{name}/unlock", { params: { path: { name } } })),
    onSettled: () =>
      Promise.all([
        queryClient.invalidateQueries({ queryKey: queryKeys.skills }),
        queryClient.invalidateQueries({ queryKey: queryKeys.kingdom }),
      ]),
  });
}
