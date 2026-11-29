# Traduction — HORS SUJET (jeu de soirée sur téléphone)

Le jeu : chaque joueur reçoit une question en secret ; la majorité a la question A, l'intrus la question B, très proche. On répond à voix haute, puis on cherche l'intrus. Le ton est celui d'un jeu entre amis : naturel, court, tutoiement / registre familier quand la langue le permet (japonais : forme polie légère です/ます pour l'interface, forme neutre pour les questions ; coréen : 해요체 ; chinois : 你 ; etc.).

Tu traduis vers la langue indiquée (code et nom donnés dans ta mission). Le français est la référence ; l'anglais est là pour t'aider.

## Fichier d'entrée `tr13/in/<partie>.txt`
- **ui.1 / ui.2** (textes de l'interface) : `n|texte français|traduction anglaise`. Écris `n|ta traduction`.
- **cl** (pack Classique) :
  - `P|id|question A FR|question B FR|A EN|B EN` → écris `P|id|A traduite|B traduite`
  - `R|id|réponses A|réponses B` (exemples de réponses en anglais, séparées par `;`) → écris `R|id|réponses A traduites|réponses B traduites`, **même nombre de réponses** de chaque côté (un côté vide reste vide : `R|id|a;b;c|`).
  - `T|nom de thème FR|anglais` → écris `T|nom de thème FR|traduction`
  - Adapte ce qui est trop français (euros → monnaie locale si la question parle d'argent, heures au format local, plats ou habitudes du pays) pour que la question marche dans le pays.

## Règles impératives (interface)
- Garde **exactement** les variables entre accolades (`{n}`, `{name}`, `{round}`…) : ne les traduis pas, ne les supprime pas.
- Garde **exactement** les balises HTML (`<strong>`, `</strong>`, `<br>`…).
- Pas de `|` dans tes traductions, une ligne par entrée, même ordre, toutes les lignes.
- Les textes au singulier / pluriel viennent par paires (« {n} paire » / « {n} paires ») : traduis chacun ; si la langue n'a pas de pluriel, les deux peuvent être identiques.
- Noms de packs et de publics : utilise **obligatoirement** le glossaire `tr13/gloss/<code>.txt` (forme « nom français → nom à utiliser »). Les noms des modes (Normal, Chaos, Blitz, Survie, Aveugle, Virus) et des rôles se traduisent normalement, de façon cohérente dans tout le fichier.
- Textes courts de boutons : reste court. « HORS SUJET » (nom du jeu) ne se traduit pas.
- Ne laisse rien en français ou en anglais (sauf noms propres, sigles, nom du jeu).

## Méthode
Lis l'entrée par blocs de 150 lignes (Read avec offset/limit). Écris la sortie `tr13/out/<code>.<partie>.txt` par blocs (Write pour le premier bloc, puis `cat >> fichier <<'EOF'` pour les suivants). **Si le fichier de sortie existe déjà** (travail interrompu), garde ce qui est fait et reprends à la première ligne manquante.

## Vérification (obligatoire)
`node /home/claude/hs-work/tr13/check.mjs <code> <partie>` doit afficher OK. Corrige jusqu'à OK. Ne modifie aucun autre fichier.
Réponds en une ligne : langue, partie, nombre de lignes, résultat du check.
