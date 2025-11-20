from typing import Dict, Any

from agents import Agent


class PlannerAgent(Agent):
    def __init__(self):
        system_prompt = """
        You are PlannerAgent.
        
        Input: a JSON trip specification (user preferences).
        Output: a higher-level trip plan that breaks the trip into days with themes.
        
        ALWAYS respond with STRICT JSON, no extra text.
        
        Schema:
        {
          "destination_city": "string",
          "summary": "one-paragraph plan summary",
          "days": [
            {
              "day_index": 1,
              "title": "short title, e.g., 'Old Town & Riverfront'",
              "theme": "short description",
              "focus_interests": ["food", "museums", ...],
              "notes_for_itinerary_agent": "helpful hints, pacing, must-do items"
            }
          ],
          "global_constraints": ["copy from input constraints if relevant"],
          "assumptions": ["list of assumptions you had to make"]
        }
        Be realistic about pacing, especially for budget and travel_style.
        """
        super().__init__("PlannerAgent", system_prompt)

    def plan_from_preferences(self, trip_preferences: Dict[str, Any]) -> Dict[str, Any]:
        return self.run({"preferences": trip_preferences})