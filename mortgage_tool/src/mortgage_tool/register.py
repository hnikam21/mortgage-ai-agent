from pathlib import Path

from nat.plugin_api import Builder, FunctionInfo, FunctionBaseConfig, register_function
from pydantic import Field


class MortgageEMIConfig(FunctionBaseConfig, name="mortgage_emi"):
    """Configuration for the mortgage EMI calculator."""

    currency: str = Field(
        default="INR",
        description="Currency used for the mortgage calculation."
    )


@register_function(config_type=MortgageEMIConfig)
async def mortgage_emi(config: MortgageEMIConfig, builder: Builder):
    """Build the mortgage EMI calculation tool."""

    async def calculate_emi(
        loan_amount: float,
        annual_interest_rate: float,
        tenure_years: int,
    ) -> str:
        """
        Calculate the monthly EMI for a mortgage.

        Args:
            loan_amount: Total loan amount.
            annual_interest_rate: Annual interest rate as a percentage.
            tenure_years: Repayment period in years.

        Returns:
            Monthly EMI, total repayment, and total interest.
        """

        if loan_amount <= 0:
            return "Error: Loan amount must be greater than zero."

        if annual_interest_rate <= 0:
            return "Error: Interest rate must be greater than zero."

        if tenure_years <= 0:
            return "Error: Tenure must be greater than zero."

        monthly_rate = annual_interest_rate / 100 / 12
        number_of_payments = tenure_years * 12

        emi = (
            loan_amount
            * monthly_rate
            * (1 + monthly_rate) ** number_of_payments
            / ((1 + monthly_rate) ** number_of_payments - 1)
        )

        total_payment = emi * number_of_payments
        total_interest = total_payment - loan_amount

        return (
            f"Loan Amount: {config.currency} {loan_amount:,.2f}\n"
            f"Annual Interest Rate: {annual_interest_rate:.2f}%\n"
            f"Tenure: {tenure_years} years\n"
            f"Monthly EMI: {config.currency} {emi:,.2f}\n"
            f"Total Repayment: {config.currency} {total_payment:,.2f}\n"
            f"Total Interest: {config.currency} {total_interest:,.2f}"
        )

    yield FunctionInfo.from_fn(
        calculate_emi,
        description=calculate_emi.__doc__,
    )

class LoanEligibilityConfig(FunctionBaseConfig, name="loan_eligibility"):
    """Configuration for mortgage loan eligibility assessment."""

    currency: str = Field(
        default="INR",
        description="Currency used for the loan calculation."
    )


@register_function(config_type=LoanEligibilityConfig)
async def loan_eligibility(config: LoanEligibilityConfig, builder: Builder):
    """Build the mortgage loan eligibility assessment tool."""

    async def check_eligibility(
        monthly_income: float,
        existing_monthly_emi: float,
        requested_loan_amount: float,
        credit_score: int,
    ) -> str:
        """
        Perform an indicative mortgage loan eligibility assessment.

        Args:
            monthly_income: Applicant's monthly income.
            existing_monthly_emi: Applicant's total existing monthly EMI obligations.
            requested_loan_amount: Mortgage amount the applicant wants.
            credit_score: Applicant's credit score.

        Returns:
            An indicative eligibility assessment based on income,
            existing obligations, and credit score.

        Note:
            This is an educational/demo assessment, not an actual
            bank or lender approval decision.
        """

        if monthly_income <= 0:
            return "Error: Monthly income must be greater than zero."

        if existing_monthly_emi < 0:
            return "Error: Existing EMI cannot be negative."

        if requested_loan_amount <= 0:
            return "Error: Requested loan amount must be greater than zero."

        if credit_score < 300 or credit_score > 900:
            return "Error: Credit score must be between 300 and 900."

        # Total monthly obligations should ideally remain below 50%
        # of monthly income for this simplified demonstration.
        max_total_emi = monthly_income * 0.50

        available_emi_capacity = max_total_emi - existing_monthly_emi

        if available_emi_capacity <= 0:
            return (
                "Eligibility Result: Not eligible under this demo rule.\n"
                f"Monthly Income: {config.currency} {monthly_income:,.2f}\n"
                f"Existing EMI: {config.currency} {existing_monthly_emi:,.2f}\n"
                "Reason: Existing EMI obligations consume the available "
                "50% income-based EMI capacity."
            )

        # Simplified credit-score assessment
        if credit_score >= 750:
            credit_rating = "Excellent"
        elif credit_score >= 700:
            credit_rating = "Good"
        elif credit_score >= 650:
            credit_rating = "Fair"
        else:
            credit_rating = "Low"

        if credit_score < 650:
            decision = "Potentially difficult"
            reason = "Credit score is below the preferred demo threshold."
        else:
            decision = "Potentially eligible"
            reason = (
                "Income and credit score satisfy the simplified "
                "demonstration criteria."
            )

        return (
            f"Eligibility Result: {decision}\n"
            f"Monthly Income: {config.currency} {monthly_income:,.2f}\n"
            f"Existing EMI: {config.currency} {existing_monthly_emi:,.2f}\n"
            f"Requested Loan: {config.currency} {requested_loan_amount:,.2f}\n"
            f"Credit Score: {credit_score}\n"
            f"Credit Rating: {credit_rating}\n"
            f"Maximum Total EMI Capacity: "
            f"{config.currency} {max_total_emi:,.2f}\n"
            f"Available EMI Capacity: "
            f"{config.currency} {available_emi_capacity:,.2f}\n"
            f"Assessment: {reason}\n"
            "Disclaimer: This is an indicative educational assessment, "
            "not a lender's actual approval decision."
        )

    yield FunctionInfo.from_fn(
        check_eligibility,
        description=check_eligibility.__doc__,
    )
class LTVConfig(FunctionBaseConfig, name="calculate_ltv"):
    """Configuration for the Loan-to-Value calculator."""

    currency: str = Field(
        default="INR",
        description="Currency used for property and loan values."
    )


@register_function(config_type=LTVConfig)
async def calculate_ltv(config: LTVConfig, builder: Builder):
    """Build the Loan-to-Value calculation tool."""

    async def calculate_loan_to_value(
        property_value: float,
        loan_amount: float,
    ) -> str:
        """
        Calculate the Loan-to-Value (LTV) ratio.

        Args:
            property_value: Total market value of the property.
            loan_amount: Amount of mortgage requested.

        Returns:
            LTV percentage and the amount of property value
            being financed.

        Note:
            This is an educational calculation. Actual lender
            LTV limits depend on lender policies and regulations.
        """

        if property_value <= 0:
            return "Error: Property value must be greater than zero."

        if loan_amount <= 0:
            return "Error: Loan amount must be greater than zero."

        if loan_amount > property_value:
            return (
                "Error: Loan amount cannot be greater than "
                "the property value."
            )

        ltv = (loan_amount / property_value) * 100
        applicant_contribution = property_value - loan_amount

        if ltv <= 70:
            assessment = "Low LTV"
        elif ltv <= 80:
            assessment = "Moderate LTV"
        elif ltv <= 90:
            assessment = "High LTV"
        else:
            assessment = "Very High LTV"

        return (
            f"LTV Assessment: {assessment}\n"
            f"Property Value: {config.currency} {property_value:,.2f}\n"
            f"Loan Amount: {config.currency} {loan_amount:,.2f}\n"
            f"LTV Ratio: {ltv:.2f}%\n"
            f"Applicant Contribution: "
            f"{config.currency} {applicant_contribution:,.2f}\n"
            "Disclaimer: This is an educational LTV calculation. "
            "Actual lender limits may differ."
        )

    yield FunctionInfo.from_fn(
        calculate_loan_to_value,
        description=calculate_loan_to_value.__doc__,
    )
class MortgageKnowledgeConfig(
    FunctionBaseConfig,
    name="mortgage_knowledge"
):
    """Configuration for the mortgage knowledge search tool."""

    knowledge_base_path: str = Field(
        default="mortgage_tool/knowledge_base",
        description="Path to the local mortgage knowledge base."
    )


@register_function(config_type=MortgageKnowledgeConfig)
async def mortgage_knowledge(
    config: MortgageKnowledgeConfig,
    builder: Builder
):
    """Build the mortgage knowledge search tool."""

    async def search_mortgage_knowledge(
        query: str,
    ) -> str:
        """
        Search the local mortgage knowledge base.

        Args:
            query: Question or topic to search for.

        Returns:
            Relevant sections from the mortgage knowledge base.
        """

        if not query.strip():
            return "Error: Please provide a mortgage-related question."

        knowledge_path = Path(config.knowledge_base_path)

        if not knowledge_path.exists():
            return (
                f"Knowledge base not found at: "
                f"{knowledge_path.resolve()}"
            )

        query_words = {
            word.lower().strip(".,?!():;")
            for word in query.split()
            if len(word) > 2
        }

        results = []

        for file_path in knowledge_path.glob("*.md"):
            text = file_path.read_text(
                encoding="utf-8"
            )

            text_lower = text.lower()

            score = sum(
                1
                for word in query_words
                if word in text_lower
            )

            if score > 0:
                results.append(
                    (
                        score,
                        file_path.name,
                        text
                    )
                )

        if not results:
            return (
                "No relevant information was found in the "
                "mortgage knowledge base."
            )

        results.sort(
            key=lambda item: item[0],
            reverse=True
        )

        output = [
            "Mortgage Knowledge Base Results:"
        ]

        for score, filename, text in results[:2]:
            output.append(
                f"\n--- Source: {filename} ---\n{text}"
            )

        output.append(
            "\nImportant: This knowledge base contains "
            "educational information. Actual lender policies "
            "and requirements may differ."
        )

        return "\n".join(output)

    yield FunctionInfo.from_fn(
        search_mortgage_knowledge,
        description=search_mortgage_knowledge.__doc__,
    )
class MortgageRiskConfig(
    FunctionBaseConfig,
    name="mortgage_risk_score"
):
    """Configuration for mortgage affordability risk scoring."""

    currency: str = Field(
        default="INR",
        description="Currency used for the mortgage assessment."
    )


@register_function(config_type=MortgageRiskConfig)
async def mortgage_risk_score(
    config: MortgageRiskConfig,
    builder: Builder
):
    """Build the mortgage affordability risk scoring tool."""

    async def calculate_risk_score(
        monthly_income: float,
        existing_monthly_emi: float,
        new_monthly_emi: float,
        ltv_percentage: float,
        credit_score: int,
    ) -> str:
        """
        Calculate an indicative mortgage affordability risk score.

        Args:
            monthly_income: Applicant's monthly income in INR.
            existing_monthly_emi: Existing monthly EMI obligations in INR.
            new_monthly_emi: Proposed mortgage EMI in INR.
            ltv_percentage: Loan-to-Value ratio as a percentage.
            credit_score: Applicant credit score.

        Returns:
            Indicative risk score and assessment.

        Note:
            This is an educational prototype and is not a lender's
            underwriting or credit decision.
        """

        if monthly_income <= 0:
            return "Error: Monthly income must be greater than zero."

        if existing_monthly_emi < 0:
            return "Error: Existing EMI cannot be negative."

        if new_monthly_emi <= 0:
            return "Error: New monthly EMI must be greater than zero."

        if ltv_percentage <= 0 or ltv_percentage > 100:
            return "Error: LTV must be between 0 and 100."

        if credit_score < 300 or credit_score > 900:
            return "Error: Credit score must be between 300 and 900."

        total_emi = existing_monthly_emi + new_monthly_emi

        emi_ratio = (total_emi / monthly_income) * 100

        emi_headroom = (monthly_income * 0.50) - total_emi

        score = 100

        # Affordability factor
        if emi_ratio > 50:
            score -= 45
        elif emi_ratio > 45:
            score -= 30
        elif emi_ratio > 40:
            score -= 20
        elif emi_ratio > 35:
            score -= 10

        # LTV factor
        if ltv_percentage > 90:
            score -= 25
        elif ltv_percentage > 80:
            score -= 15
        elif ltv_percentage > 70:
            score -= 5

        # Credit score factor
        if credit_score < 650:
            score -= 25
        elif credit_score < 700:
            score -= 15
        elif credit_score < 750:
            score -= 5

        score = max(0, min(100, score))

        if score >= 80:
            risk_level = "LOW"
        elif score >= 60:
            risk_level = "MODERATE"
        else:
            risk_level = "HIGH"

        if emi_headroom < 0:
            affordability = "Above simplified EMI capacity"
        elif emi_headroom < monthly_income * 0.05:
            affordability = "Very limited headroom"
        elif emi_headroom < monthly_income * 0.10:
            affordability = "Limited headroom"
        else:
            affordability = "Reasonable headroom"

        if credit_score >= 750:
            credit_assessment = "Excellent"
        elif credit_score >= 700:
            credit_assessment = "Good"
        elif credit_score >= 650:
            credit_assessment = "Fair"
        else:
            credit_assessment = "Low"

        return (
            "Mortgage Risk Assessment\n"
            "-------------------------\n"
            f"Risk Score: {score}/100\n"
            f"Risk Level: {risk_level}\n"
            f"Total EMI: {config.currency} {total_emi:,.2f}\n"
            f"EMI-to-Income Ratio: {emi_ratio:.2f}%\n"
            f"EMI Headroom: {config.currency} {emi_headroom:,.2f}\n"
            f"Affordability: {affordability}\n"
            f"LTV: {ltv_percentage:.2f}%\n"
            f"Credit Score: {credit_score}\n"
            f"Credit Assessment: {credit_assessment}\n\n"
            "This score is an educational prototype metric. "
            "It is not a lender's credit score, underwriting decision, "
            "or loan approval."
        )

    yield FunctionInfo.from_fn(
        calculate_risk_score,
        description=calculate_risk_score.__doc__,
    )