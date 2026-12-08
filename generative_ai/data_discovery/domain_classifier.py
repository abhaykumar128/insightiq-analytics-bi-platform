"""Business Domain Classifier grounded in column names and extracted document signals."""

from __future__ import annotations

from typing import Any, Dict, List

DOMAIN_KEYWORDS: Dict[str, List[str]] = {
    "ecommerce": ["order_id", "cart", "sku", "product", "checkout", "freight", "shipping", "review_score", "seller", "buyer"],
    "retail": ["store", "pos", "receipt", "retail", "discount", "quantity", "unit_price", "category", "sales", "revenue"],
    "banking": ["account", "iban", "transaction", "deposit", "withdrawal", "balance", "is_fraud", "fraud", "card", "credit_limit", "loan"],
    "finance": ["invoice", "ledger", "expense", "cashflow", "fiscal", "profit", "budget", "tax", "asset", "equity", "ticker"],
    "healthcare": ["patient", "diagnosis", "icd", "hospital", "admission", "blood", "age", "medication", "clinic", "physician"],
    "human_resources": ["employee", "salary", "department", "attrition", "tenure", "hire_date", "performance_rating", "job_role", "manager"],
    "education": ["student", "grade", "gpa", "course", "enrollment", "attendance", "exam", "semester", "school", "credits"],
    "marketing": ["campaign", "impression", "click", "ctr", "conversion", "ad_spend", "channel", "lead", "roi", "funnel"],
    "logistics": ["shipment", "carrier", "transit", "warehouse", "delivery", "eta", "route", "fleet", "freight", "dispatch"],
    "manufacturing": ["defect", "machine", "batch", "yield", "downtime", "sensor", "plant", "assembly", "oee", "lot"],
    "customer_service": ["ticket", "resolution", "csat", "sla", "agent", "escalation", "priority", "complaint", "response_time"],
    "real_estate": ["property", "sqft", "bedroom", "listing", "rent", "mortgage", "neighborhood", "appraisal", "lot_size"],
}


def classify_domain(columns: List[str], document_text: str = "") -> Dict[str, Any]:
    """Classifies business domain and returns supporting matched token evidence."""
    tokens_source = " ".join(c.lower() for c in columns) + " " + document_text[:4000].lower()
    scores: Dict[str, List[str]] = {}

    for domain, keywords in DOMAIN_KEYWORDS.items():
        matched = [kw for kw in keywords if kw in tokens_source]
        if matched:
            scores[domain] = matched

    if not scores:
        if len(columns) >= 3:
            return {
                "detected_domain": "general_business",
                "confidence": 0.45,
                "evidence": ["Tabular business columns detected without domain-specific identifiers."],
            }
        return {
            "detected_domain": "unknown",
            "confidence": 0.25,
            "evidence": ["Insufficient domain-specific column names or text keywords."],
        }

    best_domain = max(scores, key=lambda d: len(scores[d]))
    matches = scores[best_domain]
    confidence = round(min(0.96, 0.45 + 0.10 * len(matches)), 2)
    return {
        "detected_domain": best_domain,
        "confidence": confidence,
        "evidence": [f"Matched signals: {', '.join(matches[:6])}"],
    }
