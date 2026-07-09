"""
agents/intake_agent.py
------------------------
First agent in the policy pipeline. Validates incoming applications for
completeness/sanity, then forwards them to the risk assessment agent.
"""

from agents.base_agent import BaseAgent
from models.entities import PolicyApplication, ApplicationStatus


class IntakeAgent(BaseAgent):
    name = "IntakeAgent"

    def register(self):
        self.bus.subscribe("application.new", self.handle_new_application)

    def handle_new_application(self, message):
        application: PolicyApplication = message.payload
        self.log(f"Received application {application.application_id} "
                  f"for {application.customer.name} ({application.coverage_type})")

        errors = self._validate(application)
        if errors:
            application.status = ApplicationStatus.DECLINED
            for e in errors:
                application.log(f"Intake validation failed: {e}")
            self.log(f"Application {application.application_id} rejected at intake: {errors}")
            self.publish("application.rejected", application)
            return

        application.status = ApplicationStatus.RECEIVED
        application.log("Passed intake validation.")
        self.log(f"Application {application.application_id} passed intake -> forwarding to risk assessment")
        self.publish("application.intake_complete", application)

    @staticmethod
    def _validate(application: PolicyApplication):
        errors = []
        if application.customer.age < 18:
            errors.append("Applicant must be 18 or older.")
        if application.coverage_amount <= 0:
            errors.append("Coverage amount must be positive.")
        if application.coverage_type == "auto" and not application.vehicle_value:
            errors.append("Vehicle value required for auto coverage.")
        if application.coverage_type == "home" and not application.property_value:
            errors.append("Property value required for home coverage.")
        return errors
