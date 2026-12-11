import type { ReactNode } from "react";
import { PlayFlagGate } from "@/components/play/BattleAvailability";

/** NEXT_PUBLIC_BATTLE_ENABLED=false pauses /play (the leaderboard stays readable). */
export default function PlayLayout({ children }: { children: ReactNode }) {
  return <PlayFlagGate>{children}</PlayFlagGate>;
}
