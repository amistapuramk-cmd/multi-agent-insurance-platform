"""
agents/claims_agent.py
-------------------------
Final claims adjudicator. Only receives claims that have already passed
fraud screening, and decides whether to approve payout (capped at the
policy's coverage amount) or reject.
"""

from agents.base_agent import BaseAgent
from models.entities import Claim, ClaimStatus


class ClaimsAgent(BaseAgent):
    name = "ClaimsAgent"

    def register(self):
        self.bus.subscribe("claim.fraud_cleared", self.handle_adjudication)

    def handle_adjudication(self, message):
        claim: Claim = message.payload

        if not claim.policy.active:
            claim.status = ClaimStatus.REJECTED
            claim.log("Rejected: policy is not active.")
            self.log(f"Claim {claim.claim_id} REJECTED (inactive policy)")
            self.publish("claim.rejected", claim)
            return

        payout = min(claim.claim_amount, claim.policy.coverage_amount)
        claim.payout_amount = payout
        claim.status = ClaimStatus.APPROVED
        claim.log(f"Approved for payout of ${payout:,.2f}")
        self.log(f"Claim {claim.claim_id} APPROVED -> payout ${payout:,.2f}")
        self.publish("claim.approved", claim)


class PayoutAgent(BaseAgent):
    """Simulates actually disbursing funds once a claim is approved."""
    name = "PayoutAgent"

    def register(self):
        self.bus.subscribe("claim.approved", self.handle_payout)

    def handle_payout(self, message):
        claim: Claim = message.payload
        claim.status = ClaimStatus.PAID
        claim.log(f"Payment of ${claim.payout_amount:,.2f} disbursed to {claim.policy.customer.name}.")
        self.log(f"Disbursed ${claim.payout_amount:,.2f} to {claim.policy.customer.name} "
                 f"for claim {claim.claim_id}")
        self.publish("claim.paid", claim)
