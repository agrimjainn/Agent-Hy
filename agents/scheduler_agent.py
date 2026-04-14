from agents.base_agents import BaseAgent

class SchedulerAgent(BaseAgent):
    async def run(self, input:dict) -> dict:
        busy_slots = input.get("busy_slots", {})
        date = input.get("date")

        all_busy = []
        for slots in busy_slots.values():
            all_busy.extend(slots)

        # TODO: Later make it upto company timing
        for hour in range(10,19):
            slot = f"{date}T{hour:02d}:00:00"

            conflict = any(
                b["start"] <= slot < b["end"] for b in all_busy
            )
            
            if not conflict:
                return {"confirmed_slot": slot, "status":"found"}
        return {"confirmed_slot": None, "status":"not_found"}

