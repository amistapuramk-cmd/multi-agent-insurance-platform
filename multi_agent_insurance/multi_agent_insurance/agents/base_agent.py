"""
agents/base_agent.py
-----------------------
Abstract base class that all agents inherit from. Provides a common
interface (name, bus access, logging) so every specialized agent looks and
behaves the same way from the orchestrator's point of view.
"""

from abc import ABC
from core.message_bus import MessageBus


class BaseAgent(ABC):
    name: str = "BaseAgent"

    def __init__(self, bus: MessageBus):
        self.bus = bus
        self.register()

    def register(self):
        """Override in subclasses to subscribe to relevant topics."""
        raise NotImplementedError

    def publish(self, topic: str, payload):
        self.bus.publish(topic=topic, sender=self.name, payload=payload)

    def log(self, message: str):
        print(f"  [{self.name}] {message}")
