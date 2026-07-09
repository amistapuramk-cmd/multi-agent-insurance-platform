"""
main.py
--------
Demonstrates the Multi-Agent Insurance Platform end to end:

  1. Submits three policy applications (low risk, high risk/referred,
     and one that gets declined at intake) through the application pipeline.
  2. Submits three claims against an issued policy (a clean claim, a
     suspicious/flagged claim, and an over-the-coverage-limit claim) through
     the claims pipeline.

Run with:
    python main.py
"""

from core.orchestrator import InsurancePlatformOrchestrator
from models.entities import Customer, PolicyApplication, Claim


def run_application_pipeline_demo(orchestrator: InsurancePlatformOrchestrator):
    print("\n" + "=" * 70)
    print("POLICY APPLICATION PIPELINE DEMO")
    print("=" * 70)

    # 1. Straightforward low-risk auto application -> should be approved
    alice = Customer(name="Alice Johnson", age=42, location="Austin, TX")
    app1 = PolicyApplication(
        customer=alice,
        coverage_type="auto",
        coverage_amount=20000,
        vehicle_value=22000,
        prior_claims=0,
    )
    orchestrator.submit_application(app1)

    # 2. High-risk young driver with a heavy prior-claims history -> referred to a human underwriter
    ben = Customer(name="Ben Carter", age=21, location="Miami, FL")
    app2 = PolicyApplication(
        customer=ben,
        coverage_type="auto",
        coverage_amount=30000,
        vehicle_value=25000,
        prior_claims=5,
    )
    orchestrator.submit_application(app2)

    # 3. Missing required data -> declined at intake
    cara = Customer(name="Cara Diaz", age=35, location="Denver, CO")
    app3 = PolicyApplication(
        customer=cara,
        coverage_type="home",
        coverage_amount=150000,
        property_value=None,  # missing on purpose
    )
    orchestrator.submit_application(app3)

    return app1, app2, app3


def run_claims_pipeline_demo(orchestrator: InsurancePlatformOrchestrator, insured_policy):
    print("\n" + "=" * 70)
    print("CLAIMS PIPELINE DEMO")
    print("=" * 70)

    # 1. Clean, reasonable claim -> should be approved and paid
    claim1 = Claim(
        policy=insured_policy,
        description="Rear bumper damage from a parking lot collision, repair estimate attached.",
        claim_amount=2500,
    )
    orchestrator.submit_claim(claim1)

    # 2. Suspicious claim -> should be flagged for investigation
    claim2 = Claim(
        policy=insured_policy,
        description="Lost items, no receipt, cash only.",
        claim_amount=19000,
    )
    orchestrator.submit_claim(claim2)

    # 3. Claim exceeding coverage -> payout capped at coverage amount
    claim3 = Claim(
        policy=insured_policy,
        description="Total loss after collision with another vehicle on the highway.",
        claim_amount=25000,
    )
    orchestrator.submit_claim(claim3)

    return claim1, claim2, claim3


def print_summary(applications, claims):
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)

    print("\nApplications:")
    for app in applications:
        print(f"  {app.application_id} | {app.customer.name:15s} | status={app.status.value:10s} "
              f"| risk={app.risk_tier} | premium={app.premium_quote}")

    print("\nClaims:")
    for claim in claims:
        print(f"  {claim.claim_id} | {claim.policy.customer.name:15s} | status={claim.status.value:10s} "
              f"| fraud_score={claim.fraud_score} | payout={claim.payout_amount}")


def main():
    orchestrator = InsurancePlatformOrchestrator(verbose=True)

    app1, app2, app3 = run_application_pipeline_demo(orchestrator)

    # Use the policy issued for Alice's approved application to run claims against
    insured_policy = next(iter(orchestrator.issued_policies.values()), None)
    if insured_policy is None:
        print("No policy was issued, skipping claims demo.")
        return

    claim1, claim2, claim3 = run_claims_pipeline_demo(orchestrator, insured_policy)

    print_summary([app1, app2, app3], [claim1, claim2, claim3])


if __name__ == "__main__":
    main()
