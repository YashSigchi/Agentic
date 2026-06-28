import json
import pytest
from unittest.mock import patch, MagicMock
from graph.intent_classifier import classify_intent
class TestClassifyIntent:
    @patch("graph.intent_classifier.get_llm")
    def test_sales_intent(self, mock_get_llm):
        mock_response = MagicMock()
        mock_response.content = json.dumps({"intent": "Sales", "confidence": 0.95})
        mock_llm = MagicMock()
        mock_llm.__or__ = MagicMock()  
        mock_chain = MagicMock()
        mock_chain.invoke.return_value = mock_response
        mock_get_llm.return_value = mock_llm
        with patch("graph.intent_classifier.PromptTemplate") as mock_pt:
            mock_pt.from_template.return_value.__or__ = MagicMock(return_value=mock_chain)
            state = {"query": "What are your pricing plans?", "execution_path": []}
            result = classify_intent(state)
            assert result["intent"] == "Sales"
            assert result["confidence"] == 0.95
            assert "intent_classifier" in result["execution_path"]
    @patch("graph.intent_classifier.get_llm")
    def test_fallback_on_error(self, mock_get_llm):
        mock_llm = MagicMock()
        mock_get_llm.return_value = mock_llm
        with patch("graph.intent_classifier.PromptTemplate") as mock_pt:
            mock_chain = MagicMock()
            mock_chain.invoke.side_effect = Exception("API Error")
            mock_pt.from_template.return_value.__or__ = MagicMock(return_value=mock_chain)
            state = {"query": "Something weird", "execution_path": []}
            result = classify_intent(state)
            assert result["intent"] == "Technical Support"
            assert result["confidence"] == 0.0
    def test_execution_path_initialised(self):
        state = {"query": "test"}
        with patch("graph.intent_classifier.get_llm") as mock_llm:
            with patch("graph.intent_classifier.PromptTemplate") as mock_pt:
                mock_chain = MagicMock()
                mock_response = MagicMock()
                mock_response.content = '{"intent": "Account", "confidence": 0.8}'
                mock_chain.invoke.return_value = mock_response
                mock_pt.from_template.return_value.__or__ = MagicMock(return_value=mock_chain)
                result = classify_intent(state)
                assert "execution_path" in result
                assert "intent_classifier" in result["execution_path"]