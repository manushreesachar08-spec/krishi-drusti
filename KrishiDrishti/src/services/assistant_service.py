"""Assistant Service

Provides contextual Q&A based on the current disease prediction and retrieved guidance.
Implements a no-LLM fallback for when API keys are missing.
"""

import os
from dataclasses import dataclass, field
from typing import List, Optional

from src.models.schemas import PredictionResult
from src.services.guidance_service import GuidanceResult

@dataclass
class AssistantResponse:
    text: str
    language: str = "en"
    sources: List[str] = field(default_factory=list)
    grounded: bool = True

def _build_grounded_prompt(question: str, prediction: PredictionResult, guidance: GuidanceResult) -> str:
    """Builds a strict, context-bound prompt for the LLM."""
    
    disease_context = f"Disease: {prediction.label} (Confidence: {prediction.confidence:.2%})\n"
    
    if guidance.found:
        symptoms = "\\n- ".join(guidance.symptoms)
        actions = "\\n- ".join(guidance.actions)
        prevention = "\\n- ".join(guidance.prevention)
        
        disease_context += (
            f"Symptoms:\\n- {symptoms}\\n\\n"
            f"Recommended Actions:\\n- {actions}\\n\\n"
            f"Prevention:\\n- {prevention}\\n"
        )
    else:
        disease_context += "No specific verified guidance is available for this condition.\\n"

    prompt = (
        "You are KrishiDrishti, a helpful and safe agricultural AI assistant.\n"
        "You must answer the user's question using ONLY the provided context.\n"
        "If the answer is not contained in the context, clearly state that you do not have that information.\n"
        "Do not invent treatments, dosages, or chemical names.\n\n"
        f"--- CONTEXT ---\n{disease_context}\n"
        f"--- USER QUESTION ---\n{question}\n"
    )
    return prompt

def answer(question: str, prediction: PredictionResult, guidance: GuidanceResult, language: str = "en") -> AssistantResponse:
    """Answer a user question based on the prediction and guidance context."""
    
    api_key = os.getenv("LLM_API_KEY")
    
    # ── No-LLM Fallback ──────────────────────────────────────────
    if not api_key:
        return AssistantResponse(
            text=(
                "I am currently operating in offline/fallback mode (no LLM API key provided). "
                "I cannot answer free-text questions right now. Please refer to the "
                "'Action Plan & Guidance' section above for verified information regarding "
                f"{prediction.label.replace('___', ' ').replace('_', ' ')}."
            ),
            language=language,
            sources=[s.title for s in guidance.sources] if guidance.found else [],
            grounded=True
        )
        
    # ── LLM Integration (Mocked for now, ready for OpenAI/Gemini) ──
    # If an API key is present, we would call the LLM here.
    # For MVP safety and demonstration, we will return a mock response that proves the context was passed.
    
    prompt = _build_grounded_prompt(question, prediction, guidance)
    
    # Mock LLM response (in a real app, this would be an API call)
    mock_response = (
        f"[Mock LLM Response]\nBased on the retrieved guidance for {prediction.label}, "
        f"the best approach is to follow the recommended actions. "
        f"For example: {guidance.actions[0] if guidance.actions else 'Consult an expert.'}"
    )
    
    return AssistantResponse(
        text=mock_response,
        language=language,
        sources=[s.title for s in guidance.sources] if guidance.found else [],
        grounded=True
    )
