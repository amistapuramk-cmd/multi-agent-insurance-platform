"""
agents/underwriting_agent.py
-------------------------------
Makes the final approve / decline / refer-to-human decision based on the
risk tier, and calculates a premium quote for approved applications.
"""

from agents.base_agent import BaseAgent
from models.entities import PolicyApplication, ApplicationStatus, Policy
import uuid


BASE_RATE = {
    "auto": 0.04,     # premium as a fraction of coverage amount, before risk loading
    "home": 0.015,
    "health": 0.06,
}

RISK_MULTIPLIER = {
    "low": 1.0,
    "medium": 1.35,
    "high": 1.9,
}


class UnderwritingAgent(BaseAgent):
    name = "UnderwritingAgent"

    def register(self):
        self.bus.subscribe("application.risk_assessed", self.handle_underwriting)

    def handle_underwriting(self, message):
        application: PolicyApplication = message.payload

        if application.risk_tier == "high" and application.risk_score >= 75:
            application.status = ApplicationStatus.REFERRED
            application.log("Referred to human underwriter: risk score too high for auto-decision.")
            self.log(f"Application {application.application_id} REFERRED to human underwriter "
                     f"(score={application.risk_score:.1f})")
            self.publish("application.referred", application)
            return

        premium = self._calculate_premium(application)
        application.premium_quote = premium
        application.status = ApplicationStatus.APPROVED
        application.log(f"Approved with quoted annual premium ${premium:,.2f}")
        self.log(f"Application {application.application_id} APPROVED -> premium ${premium:,.2f}/yr")

        policy = Policy(
            policy_id=f"POL-{uuid.uuid4().hex[:8].upper()}",
            customer=application.customer,
            coverage_type=application.coverage_type,
            coverage_amount=application.coverage_amount,
            premium=premium,
        )
        self.publish("policy.issued", policy)

    @staticmethod
    def _calculate_premium(application: PolicyApplication) -> float:
        base_rate = BASE_RATE.get(application.coverage_type, 0.03)
        multiplier = RISK_MULTIPLIER.get(application.risk_tier, 1.0)
        premium = application.coverage_amount * base_rate * multiplier
        return round(premium, 2)
