from typing import Dict, Any, Callable, Optional

from annotated_types import UpperCase

from ItineraryAgent import ItineraryAgent
from PlannerAgent import PlannerAgent
from PreferenceAgent import PreferenceAgent
from selfHealingAgent import SelfHealingAgent

State = Dict[str, Any]
NodeFunc = Callable[[State], Optional[str]]
class GraphOrchestrator:
    def __init__(self, nodes: Dict[str, NodeFunc], start_node: str):
        self.nodes = nodes
        self.start_node = start_node

    def run(self, initial_state: Optional[State] = None) -> State:
        state: State = initial_state or {}
        current = self.start_node

        while current is not None:
            if current not in self.nodes:
                raise ValueError(f"Unknown node: {current}")
            next_node = self.nodes[current](state)
            current = next_node
        return state

pref_agent = PreferenceAgent()
planner_agent = PlannerAgent()
itinerary_agent = ItineraryAgent()
self_healer = SelfHealingAgent()

PREF_SCHEMA_DESC = (
    "PreferenceAgent must output JSON with fields: "
    "destination_city, country, start_date, end_date, trip_length_days, "
    "budget_currency, budget_amount, traveler_count, travel_style, "
    "interests, constraints, notes_for_planner."
)

PLAN_SCHEMA_DESC = (
    "PlannerAgent must output JSON with fields: destination_city, summary, "
    "days (list of {day_index, title, theme, focus_interests, notes_for_itinerary_agent}), "
    "global_constraints, assumptions."
)

ITIN_SCHEMA_DESC = (
    "ItineraryAgent must output JSON with fields: destination_city, days "
    "(list of {day_index, title, blocks, day_tips}), overall_tips. "
    "Each block has: time_of_day, start_time, end_time, activities."
)


def run_with_self_healing(
        agent,
        input_data: Dict[str, Any],
        expected_schema_desc: str,
        max_attempts: int = 2
    ) -> Dict[str, Any]:
    last_error: Optional[str] = None

    inject_bug = True
    for attempt in range(max_attempts):
        try:
            print(f"[DEBUG]In attempt {attempt} for agent {agent.name}")
            if attempt == 0 and agent.name == "PreferenceAgent":
                print(f"[TEST] Injecting bug into {agent.name} for testing.")
                agent.last_raw_output = '{"oops": "this is not the expected schema"}'
                raise ValueError("Simulated JSON/SCHEMA error for testing.")

            if attempt > 0:
                print(f"[Self-healer] Retrying {agent.name}, attempt {attempt + 1}...")
            result = agent.run(input_data)
            return result
        except Exception as e:
            last_error = str(e)
            print(f"[Self-healer] {agent.name} failed: {e}")

            raw = getattr(agent, "last_raw_output", None)

            heal_request = {
                "failed_agent_name": agent.name,
                "error_message": last_error,
                "raw_output": raw,
                "expected_schema_description": expected_schema_desc,
            }

            decision = self_healer.run(heal_request)
            action = decision.get("action")
            repaired = decision.get("repaired_json")
            hint = decision.get("hint")

            print(f"[Self-healer] Decision for : {agent.name.upper()}: {action}")

            if action == "repair_output" and isinstance(repaired, dict):
                print(f"[Self-healer] Using repaired JSON for {agent.name.upper()}.")
                return repaired

            if action == "retry_with_hint" and hint:
                print(f"[Self-healer] Retrying {agent.name.upper()} with hint: {hint}")
                input_data = dict(input_data)
                input_data["self_healing_hint"] = hint
                continue

            if action in ("fallback_to_backup", "abort"):
                break;
    raise RuntimeError(f"Agent {agent.name.upper()} failed even after self-healing. Last error: {last_error}")

def node_collect_user_prompt(state: State) -> str:
    print("🧠 Simple Multi-Agent Trip Planner (Graph Orchestrator)")
    print("-------------------------------------------------------")
    user_prompt = input("Describe your trip (destination, days, budget, interests, etc.):\n> ")
    state["user_prompt"] = user_prompt
    return "preferences"

def node_preferences(state: State) -> str:
    user_prompt = state.get("user_prompt", "")

    if "test_self_healing_pref" not in state:
        ans = input("\nTest self-healing for PreferenceAgent? (y/n): ").strip().lower()
        state["test_self_healing_pref"] = (ans == "y")

    input_payload = {"user_trip_request": user_prompt}
    if state["test_self_healing_pref"]:
        input_payload["_inject_bug"] = "True"

    prefs = run_with_self_healing(
        pref_agent,
        {"user_trip_request": user_prompt},
        expected_schema_desc=PREF_SCHEMA_DESC,
    )
    state["preferences"] = prefs

    print("\n[DEBUG] Preferences JSON:")
    print(prefs)

    missing = []
    if not prefs.get("destination_city"):
        missing.append("destination_city")
    if not prefs.get("trip_length_days"):
        missing.append("trip_length_days")


    state["missing_fields"] = missing

    if missing:
        print("\n[Router] Missing important info:", missing)
        return "clarifications"
    else:
        return "planner"


def node_clarifications(state: State) -> str:
    prefs = state.get("preferences", {})
    missing = state.get("missing_fields", [])

    if "destination_city" in missing:
        dest = input("Please specify your destination city:\n> ")
        prefs["destination_city"] = dest

    if "trip_length_days" in missing:
        while True:
            days_str = input("Please specify the length of your trip in days (e.g., 3):\n> ")
            try:
                prefs["trip_length_days"] = int(days_str)
                break
            except ValueError:
                print("Invalid input. Please enter an integer value for days.")
    state["preferences"] = prefs
    state["missing_fields"] = []

    print("\n[DEBUG] Preferences after clarifications:")
    print(prefs)

    return "planner"

def node_planner(state: State) -> str:
    prefs = state["preferences"]
    plan = run_with_self_healing(
        planner_agent,
        {"preferences": prefs},
        expected_schema_desc=PLAN_SCHEMA_DESC,
    )
    state["plan"] = plan

    print("\n[DEBUG] High-level Plan JSON:")
    print(plan)

    return "itinerary"


def node_itinerary(state: State) -> Optional[str]:
    prefs = state["preferences"]
    plan = state["plan"]
    itinerary = run_with_self_healing(
        itinerary_agent,
        {"preferences": prefs, "plan": plan},
        expected_schema_desc=ITIN_SCHEMA_DESC,
    )
    state["itinerary"] = itinerary

    pretty_print_itinerary(itinerary)

    # No further node: end of graph
    return None

def pretty_print_itinerary(itinerary: dict):
    city = itinerary.get("destination_city", "Unknown city")
    print(f"\n=== Trip Itinerary for {city} ===\n")

    for day in itinerary.get("days", []):
        idx = day.get("day_index")
        title = day.get("title", f"Day {idx}")
        print(f"\n--- Day {idx}: {title} ---\n")

        for block in day.get("blocks", []):
            tod = (block.get("time_of_day") or "").capitalize()
            start = block.get("start_time") or ""
            end = block.get("end_time") or ""
            time_label = tod
            if start or end:
                time_label += f" ({start}-{end})"
            print(f"{time_label}:")
            for act in block.get("activities", []):
                name = act.get("name", "Activity")
                desc = act.get("description", "")
                cost = act.get("approx_cost", "")
                area = act.get("area_or_neighborhood", "")
                notes = act.get("notes", "")
                print(f"  - {name}")
                if area:
                    print(f"    Area: {area}")
                if cost:
                    print(f"    Cost: {cost}")
                if desc:
                    print(f"    {desc}")
                if notes:
                    print(f"    Notes: {notes}")
                print()
        day_tips = day.get("day_tips")
        if day_tips:
            print("Day tips:", day_tips)
    overall = itinerary.get("overall_tips")
    if overall:
        print("\nOverall tips:", overall)

def run_graph_orchestrator():
    nodes: Dict[str, NodeFunc] = {
        "collect_user_prompt": node_collect_user_prompt,
        "preferences": node_preferences,
        "clarifications": node_clarifications,
        "planner": node_planner,
        "itinerary": node_itinerary
    }
    orchestrator = GraphOrchestrator(nodes, start_node="collect_user_prompt")
    final_state = orchestrator.run()

if __name__ == "__main__":
    run_graph_orchestrator()
