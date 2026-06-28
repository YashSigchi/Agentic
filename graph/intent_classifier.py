import json
from langchain_core.prompts import PromptTemplate
from utils.prompts import INTENT_CLASSIFIER_PROMPT
from utils.helpers import get_llm
from utils.logger import get_logger
logger = get_logger(__name__)
def classify_intent(state: dict) -> dict:
    query = state.get("query", "")
    logger.info("Classifying intent for query: '%s'", query)
    if "execution_path" not in state or state["execution_path"] is None:
        state["execution_path"] = []
    state["execution_path"].append("intent_classifier")
    llm = get_llm(temperature=0.0)
    prompt = PromptTemplate.from_template(INTENT_CLASSIFIER_PROMPT)
    chain = prompt | llm
    try:
        response = chain.invoke({"query": query})
        raw = response.content.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[-1]  
            raw = raw.rsplit("```", 1)[0]  
            raw = raw.strip()
        result = json.loads(raw)
        intent = result.get("intent", "Technical Support")
        confidence = float(result.get("confidence", 0.0))
        logger.info("Classified intent: %s (confidence: %.2f)", intent, confidence)
        state["intent"] = intent
        state["confidence"] = confidence
    except (json.JSONDecodeError, Exception) as exc:
        logger.error("Intent classification failed: %s — falling back to Technical Support", exc)
        state["intent"] = "Technical Support"
        state["confidence"] = 0.0
    return state