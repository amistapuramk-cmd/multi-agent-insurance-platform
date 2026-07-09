"""
agents/risk_assessment_agent.py
----------------------------------
Scores an incoming application's risk level using a simple, transparent
rules-based model (swap this out for a trained ML model later if desired --
see the "Predictive Insurance Analytics" companion project for that).
"""

from agents.base_agent import BaseAgent
from models.entities import PolicyApplication, ApplicationStatus


class RiskAssessmentAgent(BaseAgent):
    name = "RiskAssessmentAgent"

    def register(self):
        self.bus.subscribe("application.intake_complete", self.handle_assessment)

    def handle_assessment(self, message):
        application: PolicyApplication = message.payload
        score = self._score_risk(application)
        application.risk_score = score
        application.risk_tier = self._tier_for_score(score)
        application.status = ApplicationStatus.RISK_ASSESSED
        application.log(f"Risk assessed: score={score:.1f}, tier={application.risk_tier}")

        self.log(f"Application {application.application_id} scored {score:.1f} "
                 f"-> tier '{application.risk_tier}'")
        self.publish("application.risk_assessed", application)

    @staticmethod
    def _score_risk(application: PolicyApplication) -> float:
        """Returns a risk score from 0 (very low risk) to 100 (very high risk)."""
        score = 0.0
        customer = application.customer

        # Age-based risk (young and very old drivers/policyholders are higher risk)
        if application.coverage_type == "auto":
            if customer.age < 25:
                score += 25
            elif customer.age > 70:
                score += 15
            else:
                score += 5

        # Prior claims history
        score += application.prior_claims * 12

        # Smoker loading for health coverage
        if application.coverage_type == "health" and application.smoker:
            score += 30

        # High coverage relative to declared asset value looks riskier
        if application.coverage_type == "auto" and application.vehicle_value:
            if application.coverage_amount > application.vehicle_value * 1.2:
                score += 15
        if application.coverage_type == "home" and application.property_value:
            if application.coverage_amount > application.property_value * 1.2:
                score += 15

        return min(score, 100.0)

    @staticmethod
    def _tier_for_score(score: float) -> str:
        if score < 20:
            return "low"
        elif score < 50:
            return "medium"
        else:
            return "high"
