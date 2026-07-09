"""
agents/fraud_detection_agent.py
----------------------------------
Screens incoming claims for suspicious characteristics using simple
heuristics (claim size relative to coverage, round-number amounts, vague
descriptions, etc.). Flags high-risk claims for manual investigation instead
of letting them go straight to auto-approval.
"""

from agents.base_agent import BaseAgent
from models.entities import Claim, ClaimStatus


SUSPICIOUS_KEYWORDS = ["lost", "no receipt", "cash only", "unwitnessed"]


class FraudDetectionAgent(BaseAgent):
    name = "FraudDetectionAgent"

    def register(self):
        self.bus.subscribe("claim.submitted", self.handle_claim)

    def handle_claim(self, message):
        claim: Claim = message.payload
        score = self._score_fraud_risk(claim)
        claim.fraud_score = score
        claim.status = ClaimStatus.FRAUD_CHECKED
        claim.log(f"Fraud screening complete: score={score:.1f}")

        if score >= 60:
            claim.status = ClaimStatus.FLAGGED
            claim.log("Flagged for manual fraud investigation.")
            self.log(f"Claim {claim.claim_id} FLAGGED (fraud score={score:.1f})")
            self.publish("claim.flagged", claim)
        else:
            self.log(f"Claim {claim.claim_id} passed fraud screening (score={score:.1f})")
            self.publish("claim.fraud_cleared", claim)

    @staticmethod
    def _score_fraud_risk(claim: Claim) -> float:
        score = 0.0

        # Claim amount close to or exceeding policy coverage is a red flag
        if claim.claim_amount >= claim.policy.coverage_amount * 0.9:
            score += 35

        # Suspiciously round numbers
        if claim.claim_amount % 1000 == 0:
            score += 15

        # Vague/suspicious language in the description
        description_lower = claim.description.lower()
        for keyword in SUSPICIOUS_KEYWORDS:
            if keyword in description_lower:
                score += 20

        # Very short, non-descriptive claims are harder to verify
        if len(claim.description.split()) < 4:
            score += 10

        return min(score, 100.0)
