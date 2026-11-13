import re
from typing import List
from core.models import Spec, Requirement

class SpecParser:
    @staticmethod
    def parse_file(file_path: str) -> Spec:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        title_match = re.search(r'^# (.*)', content, re.MULTILINE)
        title = title_match.group(1) if title_match else "Untitled Spec"

        desc_match = re.search(r'Descripción:(.*)', content)
        description = desc_match.group(1).strip() if desc_match else ""

        # Extract requirements
        requirements = []
        # Simple regex to find REQ blocks
        req_blocks = re.findall(r'### (REQ-\d+)\nDescripción:([^\n]*)\nCriterios de Aceptación:(.*?)(\n\n|#|$)', content, re.DOTALL)
        
        for req_id, desc, criteria, _ in req_blocks:
            criteria_list = [c.strip("- ").strip() for c in criteria.strip().split('\n') if c.strip("- ")]
            requirements.append(Requirement(
                id=req_id.strip(),
                title=req_id.strip(),
                description=desc.strip(),
                acceptance_criteria=criteria_list
            ))

        # Extract tech stack
        stack = []
        stack_match = re.search(r'## Stack Tecnológico\n(.*)', content)
        if stack_match:
            lines = stack_match.group(1).strip().split('\n')
            for line in lines:
                if '-' in line:
                    stack.append(line.split('-', 1)[1].strip())

        return Spec(
            title=title,
            description=description,
            requirements=requirements,
            tech_stack=stack
        )
