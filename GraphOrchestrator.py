from typing import Dict, Any, Callable, Optional

from ItineraryAgent import ItineraryAgent
from PlannerAgent import PlannerAgent
from PreferenceAgent import PreferenceAgent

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

def node_collect_user_prompt(state: State) -> str:
    print("🧠 Simple Multi-Agent Trip Planner (Graph Orchestrator)")
    print("-------------------------------------------------------")
    user_prompt = input("Describe your trip (destination, days, budget, interests, etc.):\n> ")
    state["user_prompt"] = user_prompt
    return "preferences"

def node_preferences(state: State) -> str:
    user_prompt = state.get("user_prompt", "")
    prefs = pref_agent.from_user_prompt(user_prompt)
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
    plan = planner_agent.plan_from_preferences(prefs)
    state["plan"] = plan

    print("\n[DEBUG] High-level Plan JSON:")
    print(plan)

    return "itinerary"


def node_itinerary(state: State) -> Optional[str]:
    prefs = state["preferences"]
    plan = state["plan"]
    itinerary = itinerary_agent.build_itinerary(prefs, plan)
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
