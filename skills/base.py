from abc import ABC, abstractmethod
from core.models import SkillResult
from typing import Any, Dict

class BaseSkill(ABC):
    @abstractmethod
    def execute(self, input_data: Any) -> SkillResult:
        pass
