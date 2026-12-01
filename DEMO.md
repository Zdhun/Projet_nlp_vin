# Démonstration du projet NLP

Clément Maurin, Victor Mazloum et Bastian Martin-Dereuddre

## Préparation

Lancer l’API et l’interface selon le [README](README.md), puis ouvrir [l’application](http://localhost:5173). Faire une première recommandation avant la présentation pour charger le modèle et préparer le cache.

## Trois parcours dans l’application

Saisir la description et l’accord ou l’occasion, sélectionner la couleur et régler le budget. Les autres réponses peuvent rester vides.

| Cas | Description à saisir | Plat ou occasion | Couleur | Budget |
|---|---|---|---|---:|
| Rouge fruité | Je cherche un rouge léger et fruité. J’aime les notes de cerise. | Pour une volaille rôtie. | Rouge | 30 $ |
| Blanc vif en anglais | A crisp, dry white wine with citrus and mineral notes. | For oysters. | Blanc | 25 $ |
| Effervescent sec | Je voudrais des bulles fines et sèches pour un anniversaire. | Un anniversaire entre amis. | Effervescent | 40 $ |

Pour chaque parcours, vérifier que les trois fiches respectent la couleur et le budget. Montrer la phrase qui contribue à une explication, le radar du premier vin, le classement des cinq vins et la heatmap par phrase.

## Répartition proposée pour l’oral

1. **Clément** présente le problème, les 600 vins de référence et le questionnaire.
2. **Victor** montre comment SBERT rapproche les textes français et anglais, puis présente les explications et les graphiques.
3. **Bastian** explique la pondération du score, commente l’évaluation des trois méthodes et présente les limites.

Lancer le premier parcours en direct, puis utiliser le blanc en anglais pour illustrer le bilinguisme. L’effervescent sert de troisième scénario. Le [PowerPoint](slides/Recommandation%20de%20vins%20-%20Soutenance.pptx) contient une capture du résultat et le graphique d’évaluation.

## Difficultés et réponses à présenter

- **Requêtes françaises et critiques anglaises.** Le notebook d’embeddings montre un cas où SBERT rapproche « un rouge léger et fruité pour un apéro » d’une critique anglaise. Sur le jeu global de 20 requêtes, TF-IDF atteint le meilleur Hit@3.
- **Temps du premier calcul.** Le moteur met en cache les vecteurs et les profils du catalogue. Il calcule les correspondances les plus détaillées pour les vins les mieux classés.
- **Lecture du score.** Le score global exprime la correspondance relative aux vins retenus par le budget et la couleur. La fiche, le radar et la heatmap montrent quels éléments du texte contribuent à la recommandation.
