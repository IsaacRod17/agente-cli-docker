import requests
import json
from core.models import Spec, Plan, PlanStep

class OllamaClient:
    def __init__(self, model: str = "gemma4:12b", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url

    def generate_plan(self, spec: Spec) -> Plan:
        spec_json = spec.json()
        prompt = f"""You are an expert software architect. You must read the following specification with extreme care and base your plan STRICTLY and EXCLUSIVELY on its exact contents. Do not use generic templates, assumptions, or prior examples.

Specification: 
{spec_json}

Output Requirements:
- You MUST return only a valid JSON object.
- DO NOT include any preamble, explanation, or markdown formatting (e.g., do not use ```json blocks).
- The 'skill_name' MUST BE EXACTLY one of the following: ["write_file", "docker_executor", "ast_analyzer"]. Do NOT invent new skill names.
- Preserve every output filename from the specification in the relevant step description and expected outcome.
- When a specification requires creating and running a file, put the write_file step before docker_executor and identify the same file in both steps.
- The JSON structure must be:
{{
  "plan_id": "unique_id",
  "steps": [
    {{
      "step_number": integer,
      "description": "description",
      "skill_name": "skill_name",
      "expected_outcome": "outcome"
    }}
  ]
}}

Return the JSON now."""
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "format": "json"
        }

        try:
            response = requests.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            response_data = response.json()
            
            # The response from Ollama's /api/generate usually comes in a 'response' field
            raw_response = response_data.get("response", "{}")
            plan_json = json.loads(raw_response)
            
            steps = plan_json.get("steps", [])
            return Plan(
                plan_id=plan_json.get("plan_id", "unknown"),
                steps=[PlanStep(**step) for step in steps]
            )
        except Exception as e:
            print(f"Error connecting to Ollama or parsing response: {e}")
            return Plan(plan_id="error", steps=[])

    def generate_code(self, description: str, expected_outcome: str, spec: Spec) -> str:
        prompt = f"""You are an expert software developer. Generate the complete contents of the file requested by this plan step, based strictly on the specification.

Specification:
{spec.json()}

Plan step: {description}
Expected outcome: {expected_outcome}

Return only the file contents. Do not include markdown fences, explanations, or a filename."""

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        try:
            response = requests.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            return response.json().get("response", "").strip()
        except Exception as e:
            print(f"Error connecting to Ollama for code generation: {e}")
            return ""

    def suggest_correction(self, error_message: str, context: str) -> str:
        """
        Solicita al LLM una corrección basada en el error de los tests.
        """
        prompt = f"""You are an expert software developer. A test has failed and you need to provide the corrected code.

Error: {error_message}
Context: {context}

Instructions:
- Provide ONLY the corrected code block.
- Do not include any explanations, comments, or conversational text.
- If the correction is a full file, provide the full file content.
- If it is a specific logic fix, provide the corrected snippet."""

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        try:
            response = requests.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            return response.json().get("response", "").strip()
        except Exception as e:
            print(f"Error connecting to Ollama for correction: {e}")
            return ""
