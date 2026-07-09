"""
core/message_bus.py
---------------------
A minimal pub/sub message bus that lets agents communicate without knowing
about each other directly. Each agent subscribes to one or more topics, and
the orchestrator (or any agent) can publish messages to a topic. This keeps
the system loosely coupled and easy to extend with new agents.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List
import datetime


@dataclass
class Message:
    topic: str
    sender: str
    payload: Any
    timestamp: str = field(default_factory=lambda: datetime.datetime.now().isoformat(timespec="seconds"))


class MessageBus:
    def __init__(self, verbose: bool = True):
        self._subscribers: Dict[str, List[Callable[[Message], None]]] = defaultdict(list)
        self.verbose = verbose
        self.history: List[Message] = []

    def subscribe(self, topic: str, handler: Callable[[Message], None]):
        self._subscribers[topic].append(handler)

    def publish(self, topic: str, sender: str, payload: Any):
        message = Message(topic=topic, sender=sender, payload=payload)
        self.history.append(message)
        if self.verbose:
            print(f"[{message.timestamp}] ({sender}) -> topic '{topic}'")
        for handler in self._subscribers.get(topic, []):
            handler(message)
