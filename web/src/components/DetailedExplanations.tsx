import { useState } from "react";
import { fetchDetailedExplanation } from "../api";
import type { DetailedExplanation, Recommendation } from "../types";

type ExplanationState =
  | { status: "idle" | "loading" | "error" }
  | { status: "ready"; explanations: DetailedExplanation[] };

interface DetailedExplanationsProps {
  responseId: string;
  results: Recommendation[];
}

export function DetailedExplanations({ responseId, results }: DetailedExplanationsProps) {
  const [state, setState] = useState<ExplanationState>({ status: "idle" });

  async function explain() {
    setState({ status: "loading" });
    try {
      const { explanations } = await fetchDetailedExplanation(responseId);
      setState({ status: "ready", explanations });
    } catch {
      setState({ status: "error" });
    }
  }

  return (
    <section className="detailed-explanation" aria-label="Explication assistée par IA">
      {state.status !== "ready" && (
        <button
          type="button"
          className="button button--primary"
          onClick={explain}
          disabled={state.status === "loading"}
        >
          {state.status === "error" ? "Réessayer l’explication" : "Explication détaillée"}
        </button>
      )}

      <div aria-live="polite">
        {state.status === "loading" && (
          <p className="detailed-explanation__status">Ollama prépare les explications…</p>
        )}
        {state.status === "error" && (
          <p className="detailed-explanation__status">
            L’explication détaillée est indisponible pour le moment. Réessayez dans quelques instants.
          </p>
        )}
        {state.status === "ready" && (
          <>
            <h2 className="charts__title">Explications détaillées</h2>
            <div className="detailed-explanation__list">
              {state.explanations.map(({ wine_id, text }) => (
                <article key={wine_id}>
                  <h3>{results.find((r) => r.wine.wine_id === wine_id)?.wine.title}</h3>
                  <p>{text}</p>
                </article>
              ))}
            </div>
          </>
        )}
      </div>
    </section>
  );
}
