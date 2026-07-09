"""
models/entities.py
--------------------
Shared data structures used across all agents: Customer, PolicyApplication,
Policy, and Claim. Kept as plain dataclasses so every agent works with the
same well-defined objects as they move through the pipeline.
"""

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional
import uuid


class ApplicationStatus(str, Enum):
    RECEIVED = "received"
    RISK_ASSESSED = "risk_assessed"
    APPROVED = "approved"
    DECLINED = "declined"
    REFERRED = "referred_to_human"


class ClaimStatus(str, Enum):
    SUBMITTED = "submitted"
    FRAUD_CHECKED = "fraud_checked"
    FLAGGED = "flagged_for_investigation"
    APPROVED = "approved"
    REJECTED = "rejected"
    PAID = "paid"


@dataclass
class Customer:
    name: str
    age: int
    location: str
    customer_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])


@dataclass
class PolicyApplication:
    customer: Customer
    coverage_type: str          # e.g. "auto", "home", "health"
    coverage_amount: float
    vehicle_value: Optional[float] = None
    property_value: Optional[float] = None
    smoker: Optional[bool] = None
    prior_claims: int = 0
    application_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: ApplicationStatus = ApplicationStatus.RECEIVED
    risk_score: Optional[float] = None
    risk_tier: Optional[str] = None
    premium_quote: Optional[float] = None
    notes: list = field(default_factory=list)

    def log(self, message: str):
        self.notes.append(message)


@dataclass
class Policy:
    policy_id: str
    customer: Customer
    coverage_type: str
    coverage_amount: float
    premium: float
    active: bool = True


@dataclass
class Claim:
    policy: Policy
    description: str
    claim_amount: float
    claim_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: ClaimStatus = ClaimStatus.SUBMITTED
    fraud_score: Optional[float] = None
    payout_amount: Optional[float] = None
    notes: list = field(default_factory=list)

    def log(self, message: str):
        self.notes.append(message)
