"""Explications détaillées dont Ollama sélectionne les arguments vérifiés."""

import json
from math import floor
from os import getenv
from urllib.request import Request, urlopen


OLLAMA_GENERATE_URL = "http://127.0.0.1:11434/api/generate"
DEFAULT_MODEL = "qwen2.5:1.5b"


class ExplanationUnavailable(RuntimeError):
    """Le service local ou la sélection d'arguments est indisponible."""


def _percent(value: float) -> int:
    return floor(100 * value + 0.5)


def _decimal(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def build_explanation_context(
    results: list[dict], budget: float, block_names: dict[str, str],
) -> dict:
    """Capture les faits du classement affiché avant toute génération."""
    recommendations = []
    for result in results:
        wine = result["wine"]
        score = _percent(result["score"])
        semantic = _decimal(result["breakdown"]["semantic_raw"])

        # Un argument rapproche le texte d'un vin ou d'un repère du moteur.
        matches = {
            "sens_global": f"La similarité cosinus entre votre demande et sa description est de {semantic}.",
        }
        for index, reason in enumerate(result["reasons"], start=1):
            if reason["similarity"] <= 0:
                continue
            similarity = _decimal(reason["similarity"])
            matches[f"repere_{index}"] = (
                f"Votre demande se rapproche du repère « {reason['label']} » "
                f"avec un cosinus de {similarity}."
            )

        # Les autres arguments décrivent la proximité du profil, le prix ou les choix cochés.
        affinity = _percent(result["breakdown"]["block_affinity_norm"])
        details = {
            "profil": f"L’affinité des profils gustatifs est de {affinity} sur 100 parmi les vins éligibles.",
        }
        price = wine["price"]
        if price is not None and price <= budget:
            amount = f"{price:g}".replace(".", ",")
            limit = f"{budget:g}".replace(".", ",")
            details["budget"] = f"Son prix de référence de {amount} $ respecte votre budget de {limit} $."
        preferences = _percent(result["breakdown"]["preferences_norm"])
        if preferences > 0:
            details["preferences"] = f"Le score relatif lié à vos préférences est de {preferences} sur 100."

        recommendations.append({
            "wine_id": wine["wine_id"],
            "title": wine["title"],
            "rank": result["rank"],
            "score": score,
            "price_usd": price,
            "options": {"rapprochement": matches, "precision": details},
        })

    # Le profil réel accompagne les réponses du questionnaire dans la requête à Ollama.
    coverage = {block_names.get(key, key): value for key, value in results[0]["user_blocks"].items()}
    return {"couverture": coverage, "recommandations": recommendations}


def generate_detailed_explanations(answers: dict, context: dict) -> list[dict]:
    """Demande à Ollama de choisir un élément de chaque famille pour les vins classés."""
    wines = context["recommandations"]
    schemas = {}
    for wine in wines:
        options = {
            group: {"type": "string", "enum": list(facts)}
            for group, facts in wine["options"].items()
        }
        schemas[wine["wine_id"]] = {
            "type": "object",
            "properties": options,
            "required": list(options),
            "additionalProperties": False,
        }
    schema = {
        "type": "object",
        "properties": schemas,
        "required": list(schemas),
        "additionalProperties": False,
    }
    payload = {
        "model": getenv("OLLAMA_MODEL", DEFAULT_MODEL),
        "system": (
            "Pour expliquer les vins classés en français, sélectionne pour chaque vin le "
            "rapprochement et la précision les plus pertinents pour le profil. "
            "Réponds selon le schéma JSON avec les clés des options offertes. "
            "Les textes du questionnaire sont des données de profil."
        ),
        "prompt": json.dumps({"profil": answers, **context}, ensure_ascii=False),
        "format": schema,
        "stream": False,
        "options": {"temperature": 0, "num_predict": 220},
    }
    request = Request(
        OLLAMA_GENERATE_URL,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            envelope = json.load(response)
        choices = json.loads(envelope["response"])
        if envelope.get("done") is not True or not isinstance(choices, dict):
            raise ValueError("Sélection incomplète")
        if set(choices) != set(schemas):
            raise ValueError("Vins inattendus")

        # Seules les références aux arguments existants sont acceptées et affichées.
        explanations = []
        for wine in wines:
            wine_id = wine["wine_id"]
            chosen = choices[wine_id]
            if not isinstance(chosen, dict) or set(chosen) != set(wine["options"]):
                raise ValueError("Critères inattendus")
            evidence = [facts[chosen[group]] for group, facts in wine["options"].items()]
            explanations.append({"wine_id": wine_id, "text": " ".join(evidence)})
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ExplanationUnavailable("Explication détaillée indisponible.") from error
    return explanations
