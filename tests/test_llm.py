"""Vérifie que le bonus conserve l'association entre arguments et vins."""

from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.error import URLError

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import llm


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
