"use client";

import { useKingdom } from "../../../features/kingdom/useKingdom";
import { SkillScreen } from "../../../features/skills/SkillScreen";

export default function Page() {
  const kingdom = useKingdom();
  return <SkillScreen knowledgePoints={kingdom.data?.knowledge_points ?? 0} />;
}
