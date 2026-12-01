"""Vérifie que le bonus conserve l'association entre arguments et vins."""

from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.error import URLError

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import llm
from src.explain import SentenceAnalysis


def test_context_prioritizes_user_phrase_and_tasting_note(monkeypatch):
    phrase = "Je cherche un rosé sec."
    analysis = SentenceAnalysis([phrase], {}, {}, np.array([[1.0, 0.0]]))
    monkeypatch.setattr(llm, "encode", lambda notes: np.array([[0.8, 0.6], [0.0, 1.0]]))
    context = llm.build_explanation_context(
        [{
            "wine": {
                "wine_id": "W1",
                "title": "Rosé",
                "price": 18,
                "description": "There are fresh citrus notes. The finish is crisp.",
            },
            "score": 0.9,
            "rank": 1,
            "breakdown": {"semantic_raw": 0.59, "block_affinity_norm": 0.97, "preferences_norm": 0.4},
            "user_blocks": {"structure": 0.68},
        }],
        analysis,
        25,
        {"structure": "Structure en bouche"},
    )
    wine = context["recommandations"][0]
    assert wine["similarite_semantique"] == 0.59
    assert list(wine["options"]["rapprochement"]) == ["extrait_1", "extrait_2"]
    assert phrase in wine["options"]["rapprochement"]["extrait_1"]
    assert "fresh citrus notes" in wine["options"]["rapprochement"]["extrait_1"]
    assert "18 $" in wine["options"]["precision"]["budget"]


def test_selects_verified_facts_for_each_wine(monkeypatch):
    wines = [
        {"wine_id": "W1", "options": {
            "rapprochement": {"repere_1": "Repère fruité.", "sens_global": "Cosinus de 0,61."},
            "precision": {"budget": "Le prix est de 23 $."},
        }},
        {"wine_id": "W2", "options": {
            "rapprochement": {"repere_1": "Repère floral."},
            "precision": {"profil": "Affinité de 80 sur 100."},
        }},
    ]
    choices = {
        "W2": {"rapprochement": "repere_1", "precision": "profil"},
        "W1": {"rapprochement": "sens_global", "precision": "budget"},
    }

    def mock_ollama(request, timeout):
        payload = json.loads(request.data)
        assert timeout == 30
        assert payload["stream"] is False
        assert json.loads(payload["prompt"])["profil"] == {"description": "Un rouge fruité"}
        assert payload["format"]["required"] == ["W1", "W2"]
        return BytesIO(json.dumps({"done": True, "response": json.dumps(choices)}).encode())

    monkeypatch.setattr(llm, "urlopen", mock_ollama)
    assert llm.generate_detailed_explanations(
        {"description": "Un rouge fruité"}, {"recommandations": wines},
    ) == [
        {"wine_id": "W1", "text": "Cosinus de 0,61. Le prix est de 23 $."},
        {"wine_id": "W2", "text": "Repère floral. Affinité de 80 sur 100."},
    ]


def test_rejects_an_argument_absent_from_the_wine(monkeypatch):
    wines = [{"wine_id": "W1", "options": {
        "rapprochement": {"sens_global": "Cosinus de 0,61."},
        "precision": {"profil": "Affinité de 80 sur 100."},
    }}]
    choices = {"W1": {"rapprochement": "repere_invente", "precision": "profil"}}
    payload = json.dumps({"done": True, "response": json.dumps(choices)}).encode()
    monkeypatch.setattr(llm, "urlopen", lambda *args, **kwargs: BytesIO(payload))

    with pytest.raises(llm.ExplanationUnavailable):
        llm.generate_detailed_explanations({}, {"recommandations": wines})


def test_reports_unavailable_ollama(monkeypatch):
    def offline(*args, **kwargs):
        raise URLError("Connexion refusée")

    monkeypatch.setattr(llm, "urlopen", offline)
    with pytest.raises(llm.ExplanationUnavailable):
        llm.generate_detailed_explanations({}, {"recommandations": []})
