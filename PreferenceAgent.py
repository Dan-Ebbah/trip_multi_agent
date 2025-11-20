from typing import Dict, Any

from agents import Agent


class PreferenceAgent(Agent):
    def __init__(self):
        system_prompt = """
        You are PreferenceAgent.
        
        Goal: Convert a user's free-text trip request into a clean JSON spec.
        
        ALWAYS respond with a STRICT JSON, no extra text.
        
        Schema:
        {
            "destination_city": "string or null",
            "country": "string or null",
            "start_date": "YYYY-MM-DD or null",
            "end_date": "YYYY-MM-DD or null",
            "trip_length_days": "integer or null",
            "budget_currency": "e.g., 'USD', 'EUR', 'CAD', or null",
            "budget_amount": "number or null",
            "traveler_count": "integer",
            "travel_style": ["relaxed" | "packed" | "balanced"],
            "interests": ["food", "museums", "nightlife", "hiking", "shopping", "history", "photography", "beach", ...],
            "constraints": ["string list of relevant constraints"],
            "notes_for_planner": "short text summary for downstream agents"
        }
        If dates are not given but number of days is mentioned (e.g., '3-day trip'), fill trip_length_days.
        If nothing is mentioned, assume trip_length_days = 3 and traveller_count = 1.
        """
        super().__init__("PreferenceAgent", system_prompt)


    def from_user_prompt(self, user_prompt: str) -> Dict[str, Any]:
        return self.run({"user_trip_request": user_prompt})