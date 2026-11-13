from skills.base import BaseSkill
from core.models import SkillResult
from typing import Any, Dict

class FileWriteSkill(BaseSkill):
    def execute(self, input_data: Dict) -> SkillResult:
        """
        input_data: {
            "path": "path/to/file.py",
            "content": "code content"
        }
        """
        path = input_data.get("path")
        content = input_data.get("content")
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return SkillResult(success=True, output=f"File written to {path}")
        except Exception as e:
            return SkillResult(success=False, output="", error=str(e))
