import argparse
from typing import Dict, Any, Callable, Optional

from GraphOrchestrator import run_graph_orchestrator
from ItineraryAgent import ItineraryAgent
from PreferenceAgent import PreferenceAgent
from PlannerAgent import PlannerAgent

State = Dict[str, Any]
NodeFunc = Callable[[State], Optional[str]]


def pretty_print_itinerary(itinerary: dict):
    city = itinerary.get("destination_city", "Unknown City")
    print(f"\n=== Trip Itinerary for {city} ===\n")

    for day in itinerary.get("days", []):
        idx = day.get("day_index")
        title = day.get("title", f"Day {idx}")
        print(f"\n--- Day {idx}: {title} ---\n")

        for block in day.get("blocks", []):
            tod = block.get("time_of_day", "").capitalize()
            start = block.get("start_time") or ""
            end = block.get("end_time") or ""
            time_label = f"{tod} ({start} - {end})" if start or end else tod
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
        day_tips = day.get("days_tips")
        if day_tips:
            print("Day tips:", day_tips)
    overall_tips = itinerary.get("overall_tips")
    if overall_tips:
        print("\nOverall tips:", overall_tips)

def main():
    print("🧠 Simple Multi-Agent Trip Planner")
    print("----------------------------------")
    user_prompt = input("Describe your trip (destination, days, budget, interests, etc.):\n> ")

    pref_agent = PreferenceAgent()
    prefs = pref_agent.from_user_prompt(user_prompt)
    print("\n[DEBUG] Preferences JSON:")
    print(prefs)

    planner_agent = PlannerAgent()
    plan = planner_agent.plan_from_preferences(prefs)
    print("\n[DEBUG] High-level Plan JSON:")
    print(plan)

    itinerary_agent = ItineraryAgent()
    itinerary = itinerary_agent.build_itinerary(prefs, plan)

    pretty_print_itinerary(itinerary)

def run_graph_main():
    run_graph_orchestrator()


def parse_args():
    parser = argparse.ArgumentParser(description="Graph Orchestrator")
    parser.add_argument(
        "--mode",
        choices=["simple", "graph"],
        default="simple",
        help="Mode to run the orchestrator: 'simple' for simple multi-agent trip planner, 'graph' for graph orchestrator.",
    )
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_args()
    if args.mode == "graph":
        run_graph_main()
    else:
        main()
