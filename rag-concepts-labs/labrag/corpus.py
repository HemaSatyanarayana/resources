"""A tiny labelled corpus the labs retrieve from and evaluate against.

It is a fictional SaaS help centre — small enough to reason about by hand, but
with real metadata (category, product, year) for the filtering lab and a gold
relevance set for the evaluation lab.

    DOCUMENTS   list[Doc]      the knowledge base
    QUERIES     list[EvalQuery] question + the ids that should come back

Because the test suite's embedder is *lexical* (see labrag.embeddings), every
gold query deliberately shares vocabulary with its relevant documents. That is
what makes retrieval deterministic without a real embedding model — and it is
also why the "synonym" query in the evaluation lab is expected to miss: it is
the built-in demonstration of a lexical retriever's blind spot.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Doc:
    id: int
    text: str
    category: str
    product: str
    year: int


@dataclass(frozen=True)
class EvalQuery:
    question: str
    relevant_ids: tuple[int, ...]
    note: str = ""


DOCUMENTS: list[Doc] = [
    Doc(1, "To reset your password, open Settings, choose Security, and click "
            "Reset Password. A reset link is emailed to you.",
        "security", "webapp", 2024),
    Doc(2, "Passwords must be at least 12 characters and are rotated every 90 "
            "days. Reused passwords are rejected by the security policy.",
        "security", "webapp", 2023),
    Doc(3, "Enable two-factor authentication under Security settings. We support "
            "authenticator apps and hardware keys for login.",
        "security", "webapp", 2024),
    Doc(4, "We accept credit cards, PayPal, and bank transfer. Invoices are "
            "billed monthly and payment is charged on the first of the month.",
        "billing", "webapp", 2024),
    Doc(5, "To update your billing card, open the Billing page and choose Update "
            "Payment Method. The change applies to your next invoice.",
        "billing", "webapp", 2023),
    Doc(6, "Refunds are issued to the original payment method within 14 days. "
            "Contact billing support to request a refund on an invoice.",
        "billing", "webapp", 2024),
    Doc(7, "Authenticate API requests with a bearer token in the Authorization "
            "header. Generate an API key from the Developer settings page.",
        "api", "platform", 2024),
    Doc(8, "The API is rate limited to 100 requests per minute per key. Exceeding "
            "the limit returns HTTP 429 with a Retry-After header.",
        "api", "platform", 2023),
    Doc(9, "Paginate list endpoints with the cursor parameter. Each response "
            "includes a next_cursor field until there are no more results.",
        "api", "platform", 2024),
    Doc(10, "New team members are invited by email from the Members page. The "
            "invite expires after seven days if it is not accepted.",
        "onboarding", "webapp", 2024),
    Doc(11, "During onboarding you import data with a CSV upload. Columns are "
            "mapped to fields in the import wizard before the import runs.",
        "onboarding", "webapp", 2023),
    Doc(12, "Roles control access: an admin manages members and billing, while a "
            "viewer has read-only access to dashboards.",
        "onboarding", "webapp", 2024),
]

#: id -> Doc, for convenient lookup in tests and demos.
BY_ID: dict[int, Doc] = {d.id: d for d in DOCUMENTS}


QUERIES: list[EvalQuery] = [
    EvalQuery("how do I reset my password", (1,),
              "clean lexical hit: shares 'reset', 'password'"),
    EvalQuery("what payment methods do you accept", (4,),
              "shares 'payment', 'accept'"),
    EvalQuery("how do I authenticate api requests", (7,),
              "shares 'authenticate', 'api', 'requests'"),
    EvalQuery("what happens when I hit the rate limit", (8,),
              "shares 'rate', 'limit'"),
    EvalQuery("how do I invite a new team member", (10,),
              "shares 'invite'/'members', 'team'"),
    EvalQuery("how do I get my money back", (6,),
              "SYNONYM MISS: means 'refund' but shares no words with doc 6 — "
              "the lexical embedder cannot find it. This is the point."),
]
