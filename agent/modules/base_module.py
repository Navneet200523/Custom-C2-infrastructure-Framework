from abc import ABC, abstractmethod

class BaseModule(ABC):
    """
    All agent modules inherit this class.
    Enforces a consistent name / description / execute interface.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Command name used from the C2 dashboard"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """One-line description shown in module list"""
        pass

    @abstractmethod
    def execute(self, args: str = "") -> str:
        """Run the module and return string result to C2"""
        pass

    def help(self) -> str:
        return f"{self.name:<20} {self.description}"
