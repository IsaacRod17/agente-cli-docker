from core.parser import SpecParser
from utils.llm_client import OllamaClient
from skills.docker_executor import DockerExecutorSkill
from skills.file_operations import FileWriteSkill
from skills.ast_analyzer import ASTAnalyzerSkill
import os
import re
from typing import Optional

class Agent:
    def __init__(self):
        self.llm = OllamaClient()
        self.skills = {
            "docker_executor": DockerExecutorSkill(),
            "write_file": FileWriteSkill(),
            "ast_analyzer": ASTAnalyzerSkill()
        }

    @staticmethod
    def _extract_file_path(text: str) -> Optional[str]:
        quoted_paths = re.findall(r"[`\"']([^`\"']+\.[A-Za-z0-9]+)[`\"']", text)
        candidates = quoted_paths or re.findall(
            r"(?<![\w])(?:[A-Za-z]:[\\/])?[\w.\\/-]+\.[A-Za-z0-9]+",
            text
        )
        for path in candidates:
            filename = os.path.basename(path.replace("\\", "/"))
            stem, extension = os.path.splitext(filename)
            if stem and not stem.isdigit() and extension:
                return path
        return None

    def run(self, spec_path: str):
        # 1. Parse Spec
        print(f"--- Parsing Spec: {spec_path} ---")
        spec = SpecParser.parse_file(spec_path)
        
        # 2. Planning
        print("--- Generating Plan ---")
        plan = self.llm.generate_plan(spec)
        print(f"Plan Generated: {plan.plan_id}")

        # 3. Execution Loop
        generated_file_path = None
        for step in plan.steps:
            print(f"Executing Step {step.step_number}: {step.description}")
            
            # Select and execute skill
            skill = self.skills.get(step.skill_name)
            if not skill:
                print(f"Skill {step.skill_name} not found.")
                continue
            
            input_data = {}
            if step.skill_name == "write_file":
                file_path = self._extract_file_path(
                    f"{step.description}\n{step.expected_outcome}"
                )
                if not file_path:
                    print("Failure detected: write_file step does not specify an output file.")
                    continue
                generated_file_path = file_path
                content = self.llm.generate_code(
                    step.description,
                    step.expected_outcome,
                    spec
                )
                if not content:
                    print("Failure detected: the LLM returned no file content.")
                    continue
                input_data = {"path": file_path, "content": content}
            elif step.skill_name == "docker_executor":
                file_path = generated_file_path or self._extract_file_path(
                    f"{step.description}\n{step.expected_outcome}"
                )
                if not file_path:
                    print("Failure detected: docker_executor step does not specify a file to run.")
                    continue
                input_data = {
                    "image": "python:3.10-slim",
                    "file_path": file_path
                }
            elif step.skill_name == "ast_analyzer":
                file_path = generated_file_path or self._extract_file_path(
                    f"{step.description}\n{step.expected_outcome}"
                )
                input_data = {"file_path": file_path}

            result = skill.execute(input_data)
            if step.skill_name == "write_file" and result.success:
                print(f"Contenido escrito en {generated_file_path}:")
                print(
                    input_data["content"],
                    end="" if input_data["content"].endswith("\n") else "\n"
                )
            
            # 4. Verification and Self-Correction
            if result.success:
                print(f"Success: {result.output}")
            else:
                print(f"Failure detected: {result.error}")
                print("--- Attempting Self-Correction ---")
                
                ast_summary = "No additional context"
                if generated_file_path and os.path.isfile(generated_file_path):
                    analyzer = self.skills["ast_analyzer"]
                    analysis_result = analyzer.execute({"file_path": generated_file_path})
                    if analysis_result.success and generated_file_path.endswith(".py"):
                        ast_summary = analysis_result.output
                    elif not analysis_result.success:
                        ast_summary = f"AST analysis failed: {analysis_result.error}"

                current_file = ""
                if generated_file_path and os.path.isfile(generated_file_path):
                    try:
                        with open(generated_file_path, "r", encoding="utf-8") as file:
                            current_file = file.read()
                    except OSError as e:
                        current_file = f"Could not read generated file: {e}"

                full_context = (
                    f"Description: {step.description}\n"
                    f"Expected outcome: {step.expected_outcome}\n"
                    f"File path: {generated_file_path}\n"
                    f"Structure: {ast_summary}\n"
                    f"Current file contents:\n{current_file}"
                )
                correction = self.llm.suggest_correction(result.error, full_context)
                print(f"Suggested Correction: {correction}")
                
                if not correction:
                    print("No correction returned; the generated file was left unchanged.")
                    continue
                if not generated_file_path:
                    print("Correction was not applied because no generated file is known.")
                    continue

                write_result = self.skills["write_file"].execute({
                    "path": generated_file_path,
                    "content": correction
                })
                if not write_result.success:
                    print(f"Correction could not be written: {write_result.error}")
                    continue

                print(f"Correction written to {generated_file_path}")
                retry_result = (
                    write_result
                    if step.skill_name == "write_file"
                    else skill.execute(input_data)
                )
                print(f"Re-execution success: {retry_result.success}")
                if retry_result.success:
                    print(f"Success: {retry_result.output}")
                else:
                    print(f"Failure detected: {retry_result.error}")
                
        print("--- Agent Task Completed ---")
