import pytest
from graph.router import route_after_classification, check_human_approval
class TestRouteAfterClassification:
    def test_sales_route(self):
        assert route_after_classification({"intent": "Sales"}) == "sales_agent"
    def test_technical_route(self):
        assert route_after_classification({"intent": "Technical Support"}) == "technical_agent"
    def test_billing_route(self):
        assert route_after_classification({"intent": "Billing"}) == "billing_agent"
    def test_account_route(self):
        assert route_after_classification({"intent": "Account"}) == "account_agent"
    def test_memory_route(self):
        assert route_after_classification({"intent": "Memory"}) == "memory_node"
    def test_unknown_falls_back_to_technical(self):
        assert route_after_classification({"intent": "UnknownIntent"}) == "technical_agent"
    def test_empty_intent_falls_back(self):
        assert route_after_classification({"intent": ""}) == "technical_agent"
    def test_missing_intent_key(self):
        assert route_after_classification({}) == "technical_agent"
class TestCheckHumanApproval:
    def test_approval_required(self):
        assert check_human_approval({"requires_approval": True}) == "human_approval"
    def test_approval_not_required(self):
        assert check_human_approval({"requires_approval": False}) == "supervisor"
    def test_missing_key_defaults_to_supervisor(self):
        assert check_human_approval({}) == "supervisor"