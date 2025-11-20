from typing import Dict, Any
from agents import Agent

class ItineraryAgent(Agent):
    def __init__(self):
        system_prompt = """
        You are ItineraryAgent.
        
        Input: high-levl plan + preferences.
        Output: a detailed hourly-ish itinerary.
        
        ALWAYS respond with STRICT JSON, no extra text.
        
        Schema:
        {
            "destination_city": "string",
            "days": [
                {
                    "day_index": 1,
                    "title": "string",
                    "blocks": [
                        {
                            "time_of_day": "morning" | "afternoon" | "evening",
                            "start_time": "approx, like '09:00' or null",
                            "end_time": "approx, like '12:30' or null",
                            "activities": [
                                {
                                    "name": "short activity title",
                                    "description": "2-3 sentence description",
                                    "approx_cost": "string like '~15 CAD' or 'free'",
                                    "area_or_neighborhood": "string or null",
                                    "notes": "walking distance? tickets? reservations?"
                                }    
                            ]
                        }
                    ],
                    "days_tips": "tips about local customs, transit, dining, etc."
                }
            ],
            "overall_tips": "string with general tips for the whole trip"
        }
        
        Be concrete: name specific neighborhoods/areas and classic sights, but don't fabricate exact ticket prices; use approximate wording.
        Respect the budget style and avoid overloading days.
        """
        super().__init__("ItineraryAgent", system_prompt)

    def build_itinerary(self, prefs: Dict[str, Any], plan: Dict[str, Any]) -> Dict[str, Any]:
        input_data = {
            "preferences": prefs,
            "plan": plan
        }
        return self.run(input_data)