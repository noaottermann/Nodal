# Plan d'action exhaustif - BUGS_AND_FEATURES.md

Ce plan détaille la résolution pas à pas et sans exception de l'intégralité des 15 points spécifiés dans `BUGS_AND_FEATURES.md`.

---

## 1. Layout, Plein Écran et Panneau des Graphiques (Tâche 1)
- **Problème identifié** :
  - `MainWindow` utilise un placement flottant manuel avec `setGeometry()` pour la barre de simulation (`simulation_bar`).
  - Lors d'un basculement entre mode fenêtré et plein écran, `graph_panel_container` s'étend sur toute la hauteur de la fenêtre ($y = 0$), empiétant sur la barre de simulation horizontale.
  - Lorsque l'onglet des graphiques est fermé, `_set_graph_panel_visible(False)` masque uniquement le contenu interne `graph_panel`, laissant `graph_panel_container` dans le layout horizontal, ce qui produit un "trou" vide sur la droite de l'écran.
- **Actions correctives** :
  - Restructurer la hiérarchie de mise en page dans `MainWindow._setup_central_widget()` :
    - `central_widget` contient un layout horizontal principal :
      1. Gauche : `components_panel`.
      2. Droite : un conteneur vertical intégrant :
         - En haut : `simulation_bar` sur toute la largeur disponible.
         - En bas : un layout horizontal contenant `self.view` (extensible, stretch 1) et `self.graph_panel` (collapsible).
  - Éliminer le widget conteneur intermédiaire redondant `graph_panel_container` : insérer directement `self.graph_panel` dans le sous-layout horizontal.
  - Dans `_set_graph_panel_visible(visible)` :
    - Définir `self.graph_panel.setVisible(visible)`.
    - Mettre à jour la géométrie de la barre d'outils et de la barre de simulation sans décalage.
  - Lors des redimensionnements (`resizeEvent`, `changeEvent` sur `WindowStateChange`), la barre de simulation reste toujours au-dessus et le panneau de graphiques s'ouvre/se ferme en dessous sans laisser aucun trou ni chevaucher la barre de simulation.

---

## 2. Icône de la Famille "Logique" (Tâche 2)
- **Problème identifié** :
  - L'icône de la catégorie logique `assets/categories/logic.png` représentait un symbole de porte logique complexe, alors que toutes les autres catégories (Topology="T", Sources="S", Passives="P", Instruments="I", etc.) sont représentées par une unique lettre majuscule colorée.
- **Actions correctives** :
  - Régénérer `assets/categories/logic.png` (taille 96x96 px) avec uniquement la lettre majuscule **"L"**, dessinée dans la couleur de la catégorie `#3d5a80` (RGB: 61, 90, 128) sur fond transparent, avec antialiasing et proportions identiques aux autres icônes alphabétiques.
  - Vérifier le rendu dans la liste des catégories de `ComponentsPanel`.

---

## 3. Schématique et Représentations Graphiques Vectorielles (Tâches 3, 6, 12, 15)
- **Flèche du Transistor BJT (Tâche 3)** :
  - Dans `TransistorItem.draw_symbol()` (`view/component_item.py`) :
  - La flèche d'émetteur était placée à $t \approx 0.6$, avec sa pointe à $(5.8, 17.4)$ soit une distance de $18.34$ px du centre, ce qui la faisait sortir du cercle de rayon $16.0$ px.
  - Reculer la flèche le long de la diagonale d'émetteur (segment reliant $(-8, 6)$ à $(15, 25)$) pour que toute la flèche (pointe et barbes) soit entièrement et lisiblement contenue à l'intérieur du cercle standard (rayon 16 px).
  - Aligner parfaitement les deux barbes symétriques le long du vecteur directeur unitaire de la diagonale :
    - NPN : flèche sortante vers $(15, 25)$.
    - PNP : flèche entrante vers $(-8, 6)$.
- **Représentations graphiques distinctes du MOSFET Canal N et Canal P (Tâche 6)** :
  - Dans `MosfetItem.draw_symbol()` (`view/component_item.py`) :
  - Repenser intégralement le dessin selon l'état `NMOS` ou `PMOS` :
    - **NMOS** : Grille isolée, canal segmenté, flèche de substrat centrale pointant **vers l'intérieur** (vers le canal).
    - **PMOS** : Flèche de substrat pointant **vers l'extérieur** (ou bulle d'inversion sur la grille + flèche sortante normalisée).
    - Raccordements exacts des bornes de grille à $(-30.0, 0.0)$, drain à $(15.0, -25.0)$ et source à $(15.0, 25.0)$.
- **Comparateur - Centrage du cycle d'hystérésis Schmitt (Tâche 12)** :
  - Dans `ComparatorItem.draw_symbol()` (`view/component_item.py`) :
  - Le cycle d'hystérésis standard IEEE était centré à $x = 0$, alors que le triangle s'amincit vers la droite (pointe à $x = 20$), ce qui donnait une impression de tassement vers la droite.
  - Décaler le cycle d'hystérésis vers la gauche d'environ 5 à 6 pixels (positionnement centré autour de $x = -5.0$) pour l'asseoir parfaitement au centre géométrique du triangle.
- **Voltmètre et Ampèremètre - Tracé vectoriel et mesure sobre (Tâche 15)** :
  - Dans `VoltmeterItem.draw_symbol()` et `AmmeterItem.draw_symbol()` (`view/component_item.py`) :
  - **Supprimer** les appels `drawText(..., "V")` et `drawText(..., "A")` qui dépendent des polices système.
  - **Dessiner vectoriellement** les lettres avec le crayon standard du symbole (`drawLine`) :
    - Lettre **"V"** : Deux segments diagonaux reliant $(-6.0, -7.0) \to (0.0, 7.0) \to (6.0, -7.0)$.
    - Lettre **"A"** : Deux segments diagonaux reliant $(-6.0, 7.0) \to (0.0, -7.0) \to (6.0, 7.0)$ et une barre horizontale $(-3.5, 2.0) \to (3.5, 2.0)$.
  - **Mesure affichée en bas** : Abandonner le style bleu/vert fluo avec fond sombre. Adopter un style sobre noir et blanc assorti aux autres composants : texte noir lisible sous le symbole (ou badge rectangulaire épuré fond blanc / bordure fine grise `#333333` et texte noir).

---

## 4. Gestion des Nœuds Orphelins & Composants Multi-Bornes (> 2 Nœuds) (Tâche 9)
- **Problème identifié** :
  - Dans `CircuitScene.delete_selection()` (`view/canvas/canvas_scene.py`), seules les bornes `item.component.node_a` et `item.component.node_b` étaient ajoutées à `candidate_nodes` lors de la suppression d'un composant.
  - Pour les composants à plus de 2 bornes (BJT, MOSFET, OpAmp, Transformer, Potentiometer, Comparator, LogicGate), les nœuds $C, D, E$, etc. n'étaient jamais examinés par `_remove_node_if_unused()`, restant ainsi indéfiniment en mémoire et sur le circuit sous forme de nœuds orphelins.
- **Actions correctives** :
  - Modifier `CircuitScene.delete_selection()` pour extraire exhaustivement **tous les nœuds** du composant :
    `comp_nodes = getattr(item.component, "nodes", [getattr(item.component, f"node_{k}", None) for k in ("a", "b", "c", "d", "e", "vcc_pos", "vcc_neg")])`
  - Ajouter chacun de ces nœuds non-nuls à `candidate_nodes`.
  - Vérifier également `Circuit.remove_node()`, `Circuit.remove_dipole()`, et le gestionnaire d'édition `EditingManager` pour garantir qu'aucun nœud orphelin ne subsiste lors d'une suppression, coupe ou réinitialisation.

---

## 5. Boîtes de Dialogue "Edit Value" et Choix d'États Visuels (Tâches 4, 6, 7, 10, 11)
- **Résolution du crash de `_render_state_icon` (Tâche 10)** :
  - Dans `MainWindow._render_state_icon(component, state_val)` :
  - La ligne `dummy = comp_class(9999, None, None)` levait un `TypeError` fatal pour tous les composants à 3, 4 ou 5 broches (`Transistor`, `MOSFET`, `OpAmp`, `Transformer`, `Comparator`).
  - Corriger la génération de l'icône d'état :
    - Cloner le composant ou utiliser le composant lui-même en basculant temporairement son état :
      ```python
      old_state = component.get_state() if hasattr(component, "get_state") else None
      component.set_state(state_val)
      item = create_component_item(component)
      # rendu du symbole dans pixmap
      if old_state is not None:
          component.set_state(old_state)
      ```
    - Cela élimine 100% des erreurs d'instanciation quel que soit le nombre de broches.
- **Généralisation du sélecteur d'états à TOUS les composants multi-états (Tâches 4, 6, 7, 10)** :
  - **Transistor BJT** : États `"NPN"` et `"PNP"` avec sélection visuelle et bascule de modèle.
  - **Transistor MOSFET** : États `"NMOS"` et `"PMOS"` (ajouter `get_state()`, `set_state()`, `get_state_options()`).
  - **OpAmp** : États `"3_terminal"` et `"5_terminal"` (choix entre AOP 3 bornes et 5 bornes dans "Edit Value").
  - **Diode** : États `"diode"` (standard), `"zener"`, `"led"`.
  - **Sources de tension / courant** : États `"DC"` et `"AC"`.
  - **Interrupteur (Switch)** : États `"open"` et `"closed"`.
- **UI des boutons d'état & Retrait de la mention "État" (Tâche 11)** :
  - Dans `_create_state_selector_widget` :
    - Supprimer le label textuel "État" (`state_label`).
    - Présenter les boutons avec **l'icône schématique en haut et le texte en-dessous** :
      - Utiliser `QToolButton` avec `setToolButtonStyle(Qt.ToolButtonTextUnderIcon)` ou un layout vertical personnalisé avec style moderne.
- **Prévisualisation en direct (Live Preview) (Tâche 11)** :
  - Dès qu'un utilisateur clique sur un bouton d'état dans la boîte de dialogue :
    - Le composant sur le canvas prend immédiatement ce nouvel état : `component.set_state(new_state)` et `item.update()`.
    - Si l'utilisateur clique sur **Annuler** (ou ferme la boîte de dialogue avec la croix / Echap) : l'état initial est restauré `component.set_state(initial_state)` et `item.update()`.
    - Si l'utilisateur clique sur **OK** : l'état est confirmé et sauvegardé.
- **Mémorisation du dernier état choisi & Synchronisation de la palette (Tâches 8, 10, 11)** :
  - Stocker dans `MainWindow` ou `ComponentsPanel` un dictionnaire des derniers états confirmés pour chaque type de composant :
    `self._last_component_states[component_type] = confirmed_state`.
  - Quand un état est confirmé :
    - Mettre à jour l'icône du composant dans la liste latérale via `ComponentsPanel.set_component_state_icon()`.
  - Quand l'utilisateur sélectionne l'outil ou glisse-dépose le composant sur le canvas :
    - Le nouveau composant est automatiquement instancié avec le dernier état choisi.

---

## 6. Nettoyage de la Palette des Composants & Traductions (Tâches 5, 13)
- **Suppression de "Diode Zener" de la palette (Tâche 13)** :
  - Dans `ComponentsPanel._build_default_components()` (`view/components_panel.py`) :
  - Supprimer l'entrée `"zener_diode"` de la section `"semiconductors"`.
  - Seul le composant unifié `"diode"` (proposant Standard, Zener et LED) reste dans la liste.
- **Clés de traduction (Tâche 5)** :
  - Ajouter la clé manquante `"action_edit_value"` dans `locales/fr.json` ("Modifier la valeur...") et `locales/en.json` ("Edit Value...").
  - Ajouter les clés des états MOSFET : `"mosfet_state_nmos"` ("Canal N (NMOS)"), `"mosfet_state_pmos"` ("Canal P (PMOS)").
  - Ajouter les clés des états AOP : `"opamp_state_3"` ("3 broches"), `"opamp_state_5"` ("5 broches (alimenté)").
  - Vérifier et compléter l'intégralité des clés de dialogue, unités et libellés dans les deux langues.

---

## 7. Vérification des 4 Modes de Simulation sur Systèmes Simples (Tâche 14)
- Valider le bon fonctionnement de systèmes simples dans les 4 modes de simulation :
  1. **Mode DC** : Circuit diviseur de tension, pont de diodes, polarisation BJT.
  2. **Mode AC** : Filtre passe-bas RC, résonance RLC à fréquence donnée.
  3. **Mode Transitoire (Transient)** : Charge/décharge de condensateur, échelon de tension, réponse impulsionnelle.
  4. **Mode Temps Réel (Realtime Transient)** : Démarrage du solveur pas-à-pas, mise à jour dynamique des potentiels et synchronisation avec le graphe sans blocage.
- Corriger tout bogue découvert dans les solveurs ou contrôleurs lors de ces vérifications.

---

## 8. Suite de Tests et Validation Complète
- Créer/enrichir la suite de tests automatisés (`tests/test_bugs_and_features_verification.py`) :
  - Test de non-régression du layout plein écran et de la fermeture de l'onglet graphiques.
  - Test de non-régression de l'icône Logique "L".
  - Test du dessin BJT (flèche dans le cercle) et MOSFET (NMOS vs PMOS).
  - Test du dialogue Edit Value pour tous les composants multi-états (BJT, MOSFET, OpAmp, Diode, Source, Switch) sans crash.
  - Test de la prévisualisation en direct et de la restauration en cas d'annulation.
  - Test de la mémorisation du dernier état choisi et de l'instanciation selon cet état.
  - Test de la suppression des composants multi-bornes sans laisser de nœuds orphelins.
  - Test du tracé vectoriel Voltmètre/Ampèremètre.
  - Test des 4 modes de simulation.
- Exécuter la suite de tests complète avec `pytest` et valider un taux de réussite de 100%.
