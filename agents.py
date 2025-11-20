import json
from typing import Dict, Any

from llm import call_llm


class Agent:
    def __init__(self, name: str, system_prompt: str):
        self.name = name
        self.system_prompt = system_prompt


    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        user_message = json.dumps(input_data, indent=2)
        raw = call_llm(self.system_prompt, [{"role": "user", "content": user_message}])

        try:
            if "```" in raw:
                start = raw.find("```")
                end = raw.rfind("```")
                code_block = raw[start:end]

                code_block.replace("```json", "").replace("```", ""). strip()
                return json.loads(code_block)
            return json.loads(raw)
        except Exception as e:
            print(f"[{self.name}] Failed to parse JSON, error: {e}")
            print("Raw response:\n", raw)
            raise
