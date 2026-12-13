# Corrections et limites de l'exécution

## Contrôles de fréquences

Le premier lancement de la sensibilité, après le cas J IT-A de Dante, a échoué au contrôle aller-retour pendant la construction de J IT-B. Une paire finissait par `e`, la suivante commençait par `e`. Dans un groupe de longueur deux, `ee` est relu comme une seule unité composée. Le chiffreur insère maintenant le remplissage ordinaire `a` si les deux bords fusionnent en relecture, et compte cet allongement. L'exemple est couvert par un test. La séquence des paires, les messages, les graines et les seuils sont inchangés. La première série de 80 messages à inventaires contrôlés avait réussi tous les allers-retours sans cette disposition. Le dossier incomplet des témoins de fréquence a été conservé hors dépôt, la série repart du début. Aucun essai de clé sur le manuscrit à ce stade.
