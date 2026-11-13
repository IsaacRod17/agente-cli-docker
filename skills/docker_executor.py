from skills.base import BaseSkill
from core.models import SkillResult
from utils.docker_utils import DockerManager
from typing import Dict
import os

class DockerExecutorSkill(BaseSkill):
    def __init__(self):
        self.docker_manager = DockerManager()

    def execute(self, input_data: Dict) -> SkillResult:
        """
        input_data: {
            "image": "python:3.10-slim",
            "file_path": "path/to/generated_script.py",
            "command": ["optional", "custom", "command"]
        }
        """
        image = input_data.get("image", "python:3.10-slim")
        command = input_data.get("command", ["pytest"])
        file_path = input_data.get("file_path")

        if file_path:
            if not os.path.isfile(file_path):
                return SkillResult(
                    success=False,
                    output="",
                    error=f"File to execute does not exist: {file_path}"
                )
            if "command" not in input_data:
                command = ["python", f"/workspace/{os.path.basename(file_path)}"]

        try:
            output = self.docker_manager.run_tests(image, command, file_path)
            return SkillResult(success=True, output=output)
        except Exception as e:
            return SkillResult(
                success=False,
                output="",
                error=f"Docker execution failed: {e}"
            )
