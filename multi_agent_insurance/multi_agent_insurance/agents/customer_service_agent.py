"""
agents/customer_service_agent.py
------------------------------------
Listens to key events across both the policy-application and claims
pipelines, and generates customer-facing notifications. In a production
system this would send real emails/SMS; here it just prints/logs the
message so you can see exactly what the customer would receive.
"""

from agents.base_agent import BaseAgent


class CustomerServiceAgent(BaseAgent):
    name = "CustomerServiceAgent"

    def register(self):
        self.bus.subscribe("application.rejected", self._notify_application_rejected)
        self.bus.subscribe("application.referred", self._notify_application_referred)
        self.bus.subscribe("policy.issued", self._notify_policy_issued)
        self.bus.subscribe("claim.flagged", self._notify_claim_flagged)
        self.bus.subscribe("claim.rejected", self._notify_claim_rejected)
        self.bus.subscribe("claim.paid", self._notify_claim_paid)

    def _notify_application_rejected(self, message):
        app = message.payload
        self._send(app.customer.name,
                   f"Your application {app.application_id} could not be processed: "
                   f"{app.notes[-1] if app.notes else 'see application notes.'}")

    def _notify_application_referred(self, message):
        app = message.payload
        self._send(app.customer.name,
                   f"Your application {app.application_id} needs a closer look by one "
                   f"of our underwriters. We'll follow up within 2 business days.")

    def _notify_policy_issued(self, message):
        policy = message.payload
        self._send(policy.customer.name,
                   f"Congratulations! Your {policy.coverage_type} policy {policy.policy_id} "
                   f"is active. Annual premium: ${policy.premium:,.2f}")

    def _notify_claim_flagged(self, message):
        claim = message.payload
        self._send(claim.policy.customer.name,
                   f"Your claim {claim.claim_id} is under additional review. "
                   f"We'll contact you if we need more information.")

    def _notify_claim_rejected(self, message):
        claim = message.payload
        self._send(claim.policy.customer.name,
                   f"Your claim {claim.claim_id} was not approved: "
                   f"{claim.notes[-1] if claim.notes else 'see claim notes.'}")

    def _notify_claim_paid(self, message):
        claim = message.payload
        self._send(claim.policy.customer.name,
                   f"Your claim {claim.claim_id} has been paid: ${claim.payout_amount:,.2f}. "
                   f"Thank you for your patience.")

    def _send(self, customer_name: str, message_text: str):
        self.log(f"Notification to {customer_name}: \"{message_text}\"")
