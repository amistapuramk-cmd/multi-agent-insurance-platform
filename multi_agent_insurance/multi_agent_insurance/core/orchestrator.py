"""
core/orchestrator.py
-----------------------
Instantiates the message bus and every agent, wiring them together into two
pipelines:

  Policy application pipeline:
    IntakeAgent -> RiskAssessmentAgent -> UnderwritingAgent -> (Policy issued)

  Claims pipeline:
    FraudDetectionAgent -> ClaimsAgent -> PayoutAgent -> (Claim paid)

CustomerServiceAgent listens across both pipelines for customer-facing
events. The orchestrator exposes simple `submit_application` and
`submit_claim` entry points used by main.py (or any other caller).
"""

from core.message_bus import MessageBus
from agents.intake_agent import IntakeAgent
from agents.risk_assessment_agent import RiskAssessmentAgent
from agents.underwriting_agent import UnderwritingAgent
from agents.fraud_detection_agent import FraudDetectionAgent
from agents.claims_agent import ClaimsAgent, PayoutAgent
from agents.customer_service_agent import CustomerServiceAgent
from models.entities import PolicyApplication, Claim, Policy


class InsurancePlatformOrchestrator:
    def __init__(self, verbose: bool = True):
        self.bus = MessageBus(verbose=verbose)
        self.issued_policies = {}   # policy_id -> Policy

        # Instantiate every agent; each one subscribes to its topics on init.
        self.intake_agent = IntakeAgent(self.bus)
        self.risk_agent = RiskAssessmentAgent(self.bus)
        self.underwriting_agent = UnderwritingAgent(self.bus)
        self.fraud_agent = FraudDetectionAgent(self.bus)
        self.claims_agent = ClaimsAgent(self.bus)
        self.payout_agent = PayoutAgent(self.bus)
        self.customer_service_agent = CustomerServiceAgent(self.bus)

        # Orchestrator keeps its own record of issued policies so it can
        # attach a real Policy object to incoming claims.
        self.bus.subscribe("policy.issued", self._record_policy)

    def _record_policy(self, message):
        policy: Policy = message.payload
        self.issued_policies[policy.policy_id] = policy

    def submit_application(self, application: PolicyApplication):
        print(f"\n=== Submitting application {application.application_id} "
              f"for {application.customer.name} ===")
        self.bus.publish("application.new", sender="Orchestrator", payload=application)
        return application

    def submit_claim(self, claim: Claim):
        print(f"\n=== Submitting claim {claim.claim_id} against policy "
              f"{claim.policy.policy_id} ===")
        self.bus.publish("claim.submitted", sender="Orchestrator", payload=claim)
        return claim
