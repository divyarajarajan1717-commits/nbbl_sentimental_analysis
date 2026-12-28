"""Domain lists for Bharat Connect (BBPS) feedback. Edit these to match your team's masters.

The complaint categories are a working list for this project, not an official NBBL
disposition master.
"""

SENTIMENTS = ["Positive", "Neutral", "Mixed", "Negative"]

EMOTIONS = [
    "Happy", "Satisfied", "Grateful", "Relieved", "Trusting", "Neutral",
    "Confused", "Anxious", "Disappointed", "Frustrated", "Angry", "Distrustful",
]

CATEGORIES = [
    "Amount debited but bill not updated",
    "Transaction failed or pending",
    "Refund or reversal delay",
    "Duplicate or wrong payment",
    "Excess charge or convenience fee",
    "Receipt or confirmation not received",
    "Biller or bill fetch issue",
    "App, website or device issue",
    "Agent behaviour or service",
    "Fraud or security concern",
    "General experience",
    "Other",
]

COMPLAINT_TYPES = ["Transaction-based", "Service-based", "Not a complaint"]

URGENCY_LEVELS = ["Critical", "High", "Medium", "Low"]

STATUSES = ["Open", "In progress", "Resolved"]

CHANNELS = [
    "Agent counter", "Business correspondent", "Mobile app", "Website",
    "Internet banking", "Branch", "IVR",
]

PAYMENT_MODES = [
    "Cash", "UPI", "Debit card", "Credit card", "Net banking", "AePS", "Prepaid wallet",
]

BILLER_CATEGORIES = [
    "Electricity", "Water", "Gas", "DTH", "Mobile postpaid", "Broadband",
    "Loan repayment", "Insurance", "Education fees", "Municipal tax",
    "Credit card bill", "Other",
]
