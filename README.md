# Automatix

Bibliothèque Python pédagogique pour construire, analyser et transformer des automates finis, des expressions régulières et des grammaires régulières.

<p align="center">
  <a href="https://youtu.be/SbjEyUnAl_4">
    <img src="https://i.ytimg.com/vi/SbjEyUnAl_4/maxresdefault.jpg" width="640" alt="Lire la présentation vidéo d’Automatix sur YouTube">
  </a>
  <br>
  <a href="https://youtu.be/SbjEyUnAl_4"><strong>▶ Regarder la présentation sur YouTube</strong></a>
</p>

[Documentation](https://optimusp-prime.github.io/Automatix/) · [Exemples détaillés](docs/EXAMPLES.md) · [État des fonctionnalités](docs/IMPLEMENTATION_STATUS.md)

## Présentation

Automatix est un projet académique de licence informatique confié par **M. Kany François**. Il met en pratique la théorie des automates et des langages formels : chaque notion du cours (accessibilité, déterminisation, minimisation, expressions régulières, grammaires, équations de langages…) devient une méthode que l’on peut exécuter, afficher et comparer à un calcul fait à la main.

Le projet **étend** la bibliothèque [automata-lib](https://github.com/caleb531/automata), dans sa version figée **9.2.0**, sans jamais modifier son code. Les nouvelles fonctionnalités sont ajoutées par héritage et par *mixins* thématiques :

- `ExtendedDFA`, `ExtendedNFA` et `ExtendedGNFA` : automates déterministes, non déterministes (avec transitions ε) et généralisés, dérivés d’une couche commune `ExtendedFA` ;
- `Regex` : expressions régulières immuables (dérivées de Brzozowski, conversion en automate) ;
- `Grammar` et `DerivationStep` : grammaires linéaires à droite et dérivations ;
- `solve_arden` et `SystemOfEquations` : équations de langages.

Les automates sont **immuables** : une transformation (`trim()`, `minimize()`, `determinize()`…) renvoie un nouvel automate et ne modifie jamais l’original. On peut donc comparer les résultats et enchaîner les opérations, par exemple `nfa.determinize().minimize().to_regex()`.

## Fonctionnalités

| Domaine | Opérations proposées |
| --- | --- |
| Parcours et graphe | Parcours en profondeur et en largeur, successeurs, prédécesseurs, cycles, composantes fortement connexes |
| Accessibilité et langage | États accessibles, coaccessibles et utiles, émondage, sous-automate induit, langage vide, fini ou universel |
| Lecture de mots | Reconnaissance, trace d’exécution, énumération et comptage des exécutions acceptantes d’un NFA |
| Transformations | Complétion, complément, minimisation (table des paires, Brzozowski), déterminisation, élimination des ε-transitions, miroir, sous-langage préfixe-clos |
| Opérations sur les langages | Produit, union, intersection, différence, concaténation, étoile, quotients par un mot, inclusion, équivalence, isomorphisme |
| Expressions régulières | Construction de Thompson, dérivées de Brzozowski, automate des dérivées, conversion automate → expression par élimination d’états ou par équations d’Arden |
| Grammaires et équations | Conversions automate ↔ grammaire linéaire à droite, dérivations, lemme d’Arden, systèmes d’équations rationnelles |
| Structures algébriques | Quotients de Myhill–Nerode, automate des résiduels, morphismes, monoïde syntaxique |
| Visualisation | Export DOT, SVG, PNG, PDF, TikZ et LaTeX, animation HTML et vidéo MP4 de la lecture d’un mot |

Les 62 objectifs du sujet sont implémentés et testés (plus de 1 500 tests `pytest`). La disponibilité d’une méthode dépend du type d’automate : par exemple, la minimisation n’existe que sur `ExtendedDFA`, la clôture ε que sur `ExtendedNFA`. Le [suivi d’implémentation](docs/IMPLEMENTATION_STATUS.md) relie chaque objectif à sa méthode, à sa classe et à ses tests.

## Installation

### Prérequis

| Élément | Version | Rôle |
| --- | --- | --- |
| Python | **3.11 ou plus** (testé avec 3.11 et 3.12) | langage du projet |
| `automata-lib` | **9.2.0 exactement** | bibliothèque étendue par Automatix |
| `graphviz` (paquet Python) | 0.21 ou plus, avant 1.0 | construction des graphes à dessiner |
| `Pillow` | 10 ou plus, avant 13 | images de l’export vidéo |

Ces dépendances Python sont déclarées dans `pyproject.toml` et installées automatiquement.

### Installer le projet

Depuis un terminal :

```bash
git clone https://github.com/Optimusp-prime/Automatix.git
cd Automatix
python -m pip install -e .
```

Pour vérifier l’installation :

```bash
python -c "from automata_extensions.fa import ExtendedDFA; print('Automatix est installé')"
```

Dans un notebook Jupyter, choisissez le noyau correspondant à l’environnement où le projet est installé.

### Dépendances facultatives

| Usage | Prérequis supplémentaire |
| --- | --- |
| Calculs, exports texte DOT, TikZ, LaTeX, animation HTML | aucun |
| Rendus SVG, PNG et PDF | logiciel [Graphviz](https://graphviz.org) (`dot` accessible dans le `PATH`) |
| Export vidéo MP4 | Graphviz et [FFmpeg](https://ffmpeg.org) |
| `show_diagram()` hérité d’automata-lib | `python -m pip install coloraide pygraphviz` |
| Tests | `python -m pip install -e ".[dev]"` (pytest) |
| Site de documentation | `python -m pip install -e ".[docs]"` (MkDocs) |

Sous Ubuntu ou WSL, Graphviz et FFmpeg s’installent avec `sudo apt install graphviz ffmpeg`. Pour la vidéo, les exécutables sont recherchés dans le `PATH`, puis dans l’environnement Python courant ; le [guide vidéo](docs/VIDEO_ANIMATION.md) détaille l’option `env_path`.

## Exemples d’usage courant

Chaque exemple est autonome : copiez-le dans un fichier ou une cellule de notebook et exécutez-le. Les commentaires indiquent la sortie obtenue.

### Créer un automate et lire des mots

```python
from automata_extensions.fa import ExtendedDFA

# Mots sur {a, b} qui se terminent par « ab ».
A = ExtendedDFA(
    states={"q0", "q1", "q2"},
    input_symbols={"a", "b"},
    transitions={
        "q0": {"a": "q1", "b": "q0"},
        "q1": {"a": "q1", "b": "q2"},
        "q2": {"a": "q1", "b": "q0"},
    },
    initial_state="q0",
    final_states={"q2"},
)

print(A.accepts("aab"), A.accepts("aba"))   # True False
print(A.execution_trace("aab"))             # ['q0', 'q1', 'q1', 'q2']
```

Un DFA incomplet doit être déclaré avec `allow_partial=True`. Dans un NFA, chaque transition mène à un **ensemble** d’états et la clé `""` note une transition ε.

### Analyser et émonder un automate

```python
from automata_extensions.fa import ExtendedDFA

# q3 est inaccessible et q2 est un puits : aucun des deux n'est utile.
A = ExtendedDFA(
    states={"q0", "q1", "q2", "q3"},
    input_symbols={"a", "b"},
    transitions={
        "q0": {"a": "q1", "b": "q2"},
        "q1": {"a": "q1", "b": "q0"},
        "q2": {"a": "q2", "b": "q2"},
        "q3": {"a": "q0", "b": "q3"},
    },
    initial_state="q0",
    final_states={"q1"},
)

print(sorted(A.accessible_states()))      # ['q0', 'q1', 'q2']
print(sorted(A.useful_states()))          # ['q0', 'q1']
B = A.trim()                              # nouvel automate, A est inchangé
print(sorted(B.states), sorted(A.states)) # ['q0', 'q1'] ['q0', 'q1', 'q2', 'q3']
print(A.is_empty(), A.is_finite())        # False False
```

Les ensembles d’états sont des `frozenset` ; `sorted()` sert seulement à obtenir un affichage stable.

### Déterminiser puis minimiser un NFA avec transitions ε

```python
from automata_extensions.fa import ExtendedNFA

# Mots sur {a, b} contenant « ab » ; la clé "" note une transition epsilon.
N = ExtendedNFA(
    states={"s", "p", "q", "r"},
    input_symbols={"a", "b"},
    transitions={
        "s": {"": {"p"}},
        "p": {"a": {"p", "q"}, "b": {"p"}},
        "q": {"b": {"r"}},
        "r": {"a": {"r"}, "b": {"r"}},
    },
    initial_state="s",
    final_states={"r"},
)

print(sorted(N.epsilon_closure("s")))    # ['p', 's']
D = N.determinize()                      # construction par sous-ensembles
M = D.minimize()
print(len(D.states), len(M.states))      # 5 3
print(M.accepts("bab"), M.accepts("ba")) # True False
```

### Combiner et comparer des langages

```python
from automata_extensions.fa import ExtendedDFA

def parite(final):
    return ExtendedDFA(
        states={"pair", "impair"},
        input_symbols={"a", "b"},
        transitions={
            "pair": {"a": "impair", "b": "pair"},
            "impair": {"a": "pair", "b": "impair"},
        },
        initial_state="pair",
        final_states={final},
    )

A = parite("pair")      # nombre pair de a
B = parite("impair")    # nombre impair de a

print(A.union(B).is_universal())          # True
print(A.intersection(B).is_empty())       # True
print(A.complement().is_equivalent(B))    # True
print(A.is_included_in(A.union(B)))       # True
```

### Passer d’une expression régulière à un automate, et retour

```python
from automata_extensions.fa import ExtendedNFA
from automata_extensions.regex import Regex

N = ExtendedNFA.from_regex("(a|b)*ab")      # construction de Thompson
D = Regex("(a|b)*ab").to_dfa()              # construction par dérivées
print(D.is_equivalent(N.determinize()))     # True

M = D.minimize()
print(M.to_regex_arden())                   # b*aa*b((bb*a|a)a*b)*
print(Regex("(a|b)*ab").derivative("a"))    # ((a|b)*a|())b
```

La syntaxe des expressions comprend les symboles d’un caractère, l’union `|`, la concaténation, l’étoile `*`, les parenthèses, et `()` pour le mot vide. `ExtendedDFA` propose aussi `to_regex()` (élimination d’états).

### Grammaires régulières et dérivations

```python
from automata_extensions.fa import ExtendedNFA

N = ExtendedNFA.from_grammar_string("""
S -> aS | bT
T -> a | ()
""")
print(N.accepts("aab"), N.accepts("aaba"), N.accepts("ba"), N.accepts("bb"))
# True True True False
print(N.to_dfa().to_grammar().derivation_tree("aab").sequence())
# Q0 => aQ0 => aaQ0 => aabQ1 => aab
```

Seules les grammaires linéaires à droite (`A -> wB`, `A -> w`) sont prises en charge.

### Dessiner et exporter

```python
from pathlib import Path

from automata_extensions.fa import ExtendedDFA

A = ExtendedDFA(
    states={"q0", "q1"},
    input_symbols={"a"},
    transitions={"q0": {"a": "q1"}, "q1": {"a": "q0"}},
    initial_state="q0",
    final_states={"q1"},
)

print(A.dot().splitlines()[0])                  # digraph {
Path("automate.pdf").write_bytes(A.pdf())        # Graphviz requis
Path("lecture.html").write_text(A.animate("aaa"), encoding="utf-8")
```

`svg()`, `png()`, `tikz()` et `latex()` fonctionnent de la même façon. Avec Graphviz et FFmpeg, `A.export_animation_video("aaa", "animation.mp4")` produit une vidéo de la lecture du mot.

## Documentation

La **[documentation en ligne](https://optimusp-prime.github.io/Automatix/)** rassemble l’introduction, les guides et les références du projet.

- [Exemples d’utilisation](docs/EXAMPLES.md) : vingt démonstrations, des parcours aux conversions et aux exports.
- [Animation vidéo](docs/VIDEO_ANIMATION.md) : rendu d’un mot accepté ou refusé.
- [Exécutions acceptantes des NFA](docs/ACCEPTING_RUNS.md) : énumération et comptage des parcours.
- [Automates par dérivées de regex](docs/DERIVATIVE_DFA.md) : construction et limites.
- [Décisions d’architecture](docs/decisions/README.md) : choix de conception et de compatibilité.

Un éditeur web expérimental de DFA (API FastAPI et interface React) est développé sur la branche [`codex/dfa-web-poc`](https://github.com/Optimusp-prime/Automatix/tree/codex/dfa-web-poc/web).

Pour consulter ou modifier le site localement :

```bash
python -m pip install -e ".[docs]"
python -m mkdocs serve
```

La [procédure de documentation](docs/DOCUMENTATION.md) décrit la vérification et la publication sur GitHub Pages.

## Développement

| Dossier | Contenu |
| --- | --- |
| `automata_extensions/` | code de l’extension (classes et mixins) |
| `tests/` | tests `pytest` |
| `docs/` | suivi d’implémentation, décisions d’architecture, site MkDocs |
| `notebooks/` | démonstrations interactives |
| `reference/automata-lib/` | copie de référence de la bibliothèque amont, jamais modifiée |

Pour installer les dépendances de développement et lancer les tests :

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

Les tests de rendu nécessitent les outils externes indiqués plus haut. Un correctif de compatibilité appliqué à l’exécution est documenté dans [l’ADR sur `cached_method`](docs/decisions/ADR-0025-cached-method-runtime-patch.md). Avant de contribuer, consultez les [règles du projet](AGENTS.md) et le [suivi d’implémentation](docs/IMPLEMENTATION_STATUS.md).
