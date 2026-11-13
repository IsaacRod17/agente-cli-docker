from skills.base import BaseSkill
from core.models import SkillResult
from typing import Dict, List
import ast
import os

class ASTAnalyzerSkill(BaseSkill):
    def execute(self, input_data: Dict) -> SkillResult:
        """
        input_data: {
            "file_path": "path/to/file.py"
        }
        """
        file_path = input_data.get("file_path")
        if not file_path or not os.path.exists(file_path):
            return SkillResult(success=False, output="", error=f"File path {file_path} is invalid.")

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                code = f.read()
            
            tree = ast.parse(code)
            structure = []

            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    structure.append(f"Class: {node.name} (Methods: {[m.name for m in node.body if isinstance(m, ast.FunctionDef)]})")
                elif isinstance(node, ast.FunctionDef):
                    # Only list top-level functions or those that aren't inside a class in this simple summary
                    structure.append(f"Function: {node.name} (Args: {[a.arg for a in node.args.args]})")

            summary = "\n".join(structure)
            return SkillResult(
                success=True,
                output=f"File Structure:\n{summary if summary else 'No classes or functions found.'}",
                error=None
            )
        except Exception as e:
            return SkillResult(success=False, output="", error=str(e))
