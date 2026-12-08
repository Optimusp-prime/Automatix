<div align="center">

# Automatix

**Automates finis, expressions régulières et grammaires régulières en Python**

*Projet pédagogique de licence informatique, confié par M. Kany François*

[![Python](https://img.shields.io/badge/Python-%E2%89%A5%203.11-34495e?style=flat-square)](https://www.python.org/) [![automata-lib](https://img.shields.io/badge/automata--lib-9.2.0-34495e?style=flat-square)](https://github.com/caleb531/automata) [![Licence](https://img.shields.io/badge/licence-MIT-34495e?style=flat-square)](LICENSE) [![Tests](https://img.shields.io/badge/tests-pytest-34495e?style=flat-square)](tests/)

<br>

<img src="docs/assets/automatix-automaton.svg" width="400" alt="Automate fini déterministe à trois états reconnaissant les mots dont le nombre de a est multiple de 3">

<sub>Automate minimal du langage { w ∈ {a, b}* : |w|<sub>a</sub> ≡ 0 (mod 3) } — rendu Graphviz.</sub>

<br>

[**Vidéo de présentation**](https://github.com/Optimusp-prime/Automatix/releases/latest/download/DIALLO_Boubacar.mp4) &nbsp;·&nbsp; [**Documentation de référence (PDF)**](https://github.com/Optimusp-prime/Automatix/releases/latest/download/Automatix-Documentation-de-reference.pdf) &nbsp;·&nbsp; [Documentation en ligne](https://optimusp-prime.github.io/Automatix/) &nbsp;·&nbsp; [Notebook de démonstration](notebooks/demonstration.ipynb) &nbsp;·&nbsp; [Exemples détaillés](docs/EXAMPLES.md) &nbsp;·&nbsp; [État des fonctionnalités](docs/IMPLEMENTATION_STATUS.md)

</div>

---

## Sommaire

1. [Présentation](#1-présentation)
2. [Fonctionnalités](#2-fonctionnalités)
3. [Installation](#3-installation)
4. [Exemples d’usage courant](#4-exemples-dusage-courant)
5. [Notebook de démonstration](#5-notebook-de-démonstration)
6. [Fondements scientifiques](#6-fondements-scientifiques)
7. [Documentation et développement](#7-documentation-et-développement)
8. [Crédits et licence](#8-crédits-et-licence)

---

## 1. Présentation

Automatix met en pratique la théorie des automates et des langages formels : chaque notion du cours (accessibilité, déterminisation, minimisation, expressions régulières, grammaires, équations de langages…) devient une méthode que l’on peut exécuter, afficher et comparer à un calcul fait à la main.

Le projet **étend** la bibliothèque [automata-lib](https://github.com/caleb531/automata) de Caleb Evans, dans sa version figée **9.2.0**, sans jamais modifier son code. Les nouvelles fonctionnalités sont ajoutées par héritage et par *mixins* thématiques :

| Objet | Rôle |
| --- | --- |
| `ExtendedDFA`, `ExtendedNFA`, `ExtendedGNFA` | automates déterministes, non déterministes (avec transitions ε) et généralisés, dérivés d’une couche commune `ExtendedFA` |
| `Regex` | expressions régulières immuables : dérivées de Brzozowski, conversion en automate |
| `Grammar`, `DerivationStep` | grammaires linéaires à droite et dérivations |
| `solve_arden`, `SystemOfEquations` | équations de langages |

Les automates sont **immuables** : une transformation (`trim()`, `minimize()`, `determinize()`…) renvoie un nouvel automate et ne modifie jamais l’original. On peut donc comparer les résultats et enchaîner les opérations, par exemple `nfa.determinize().minimize().to_regex()`.

## 2. Fonctionnalités

| Domaine | Opérations proposées |
| --- | --- |
| Parcours et graphe | parcours en profondeur et en largeur, successeurs, prédécesseurs, cycles, composantes fortement connexes |
| Accessibilité et langage | états accessibles, coaccessibles et utiles, émondage, sous-automate induit, langage vide, fini ou universel |
| Lecture de mots | reconnaissance, trace d’exécution, énumération et comptage des exécutions acceptantes d’un NFA |
| Transformations | complétion, complément, minimisation (table des paires, Brzozowski), déterminisation, élimination des ε-transitions, miroir, sous-langage préfixe-clos |
| Opérations sur les langages | produit, union, intersection, différence, concaténation, étoile, quotients par un mot, inclusion, équivalence, isomorphisme |
| Expressions régulières | construction de Thompson, dérivées de Brzozowski, automate des dérivées, conversion automate → expression par élimination d’états ou par équations d’Arden |
| Grammaires et équations | conversions automate ↔ grammaire linéaire à droite, dérivations, lemme d’Arden, systèmes d’équations rationnelles |
| Structures algébriques | quotients de Myhill–Nerode, automate des résiduels, morphismes, monoïde syntaxique |
| Visualisation | export DOT, SVG, PNG, PDF, TikZ et LaTeX, animation HTML et vidéo MP4 de la lecture d’un mot |

Les 62 objectifs du sujet sont implémentés et couverts par plus de 1 500 tests `pytest`. La disponibilité d’une méthode dépend du type d’automate : la minimisation n’existe que sur `ExtendedDFA`, la clôture ε que sur `ExtendedNFA`. Le [suivi d’implémentation](docs/IMPLEMENTATION_STATUS.md) relie chaque objectif à sa méthode, à sa classe et à ses tests.

## 3. Installation

### 3.1 Prérequis

| Élément | Version | Rôle |
| --- | --- | --- |
| Python | **3.11 ou plus** (testé avec 3.11 et 3.12) | langage du projet |
| `automata-lib` | **9.2.0** exactement | bibliothèque étendue par Automatix |
| `graphviz` (paquet Python) | ≥ 0.21, < 1 | construction des graphes à dessiner |
| `Pillow` | ≥ 10, < 13 | images de l’export vidéo |

Ces dépendances sont listées dans [`requirements.txt`](requirements.txt) et déclarées dans [`pyproject.toml`](pyproject.toml).

### 3.2 Installer le projet

```bash
git clone https://github.com/Optimusp-prime/Automatix.git
cd Automatix
python -m pip install -r requirements.txt
python -m pip install -e .
```

La seconde commande installe aussi les dépendances à elle seule ; la première permet de les installer séparément, par exemple dans un environnement existant. Pour vérifier l’installation :

```bash
python -c "from automata_extensions.fa import ExtendedDFA; print('Automatix est installé')"
```

### 3.3 Dépendances facultatives

| Usage | Prérequis supplémentaire |
| --- | --- |
| calculs, exports texte DOT, TikZ et LaTeX, animation HTML | aucun |
| rendus SVG, PNG et PDF | logiciel [Graphviz](https://graphviz.org) (`dot` accessible dans le `PATH`) |
| export vidéo MP4 | Graphviz et [FFmpeg](https://ffmpeg.org) |
| `show_diagram()` hérité d’automata-lib | `python -m pip install coloraide pygraphviz` |
| tests | `python -m pip install -e ".[dev]"` |
| site de documentation | `python -m pip install -e ".[docs]"` |
| notebook de démonstration | `python -m pip install jupyter` |

Sous Ubuntu ou WSL, Graphviz et FFmpeg s’installent avec `sudo apt install graphviz ffmpeg`. Pour la vidéo, les exécutables sont recherchés dans le `PATH`, puis dans l’environnement Python courant ; le [guide vidéo](docs/VIDEO_ANIMATION.md) détaille l’option `env_path`.

## 4. Exemples d’usage courant

Chaque exemple est autonome : copiez-le dans un fichier ou une cellule de notebook et exécutez-le. Les commentaires indiquent la sortie obtenue.

### 4.1 Créer un automate et lire des mots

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

Un DFA incomplet se déclare avec `allow_partial=True`. Dans un NFA, chaque transition mène à un **ensemble** d’états et la clé `""` note une transition ε.

### 4.2 Analyser et émonder un automate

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

### 4.3 Déterminiser puis minimiser un NFA avec transitions ε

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

### 4.4 Combiner et comparer des langages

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

### 4.5 Passer d’une expression régulière à un automate, et retour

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

### 4.6 Grammaires régulières et dérivations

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

Seules les grammaires linéaires à droite (règles `A -> wB` et `A -> w`) sont prises en charge.

### 4.7 Dessiner et exporter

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

## 5. Notebook de démonstration

Le notebook [`notebooks/demonstration.ipynb`](notebooks/demonstration.ipynb) enchaîne les usages courants en dix étapes : construction et dessin d’un automate, lecture de mots, émondage, déterminisation et minimisation, table des paires, opérations sur les langages, expressions régulières, grammaires, lemme d’Arden, structures algébriques et exports. Il est enregistré **avec ses sorties**, figures comprises : on peut le lire directement sur GitHub, sans rien installer.

Pour l’exécuter soi-même :

```bash
python -m pip install jupyter
jupyter notebook notebooks/demonstration.ipynb
```

## 6. Fondements scientifiques

Les algorithmes suivent les constructions classiques de la théorie des automates.

| Opération | Méthode Automatix | Référence |
| --- | --- | --- |
| Composantes fortement connexes | `strongly_connected_components()` | R. E. Tarjan, *SIAM J. Comput.*, 1972 |
| Déterminisation par sous-ensembles | `determinize()` | M. O. Rabin, D. Scott, *IBM J. Res. Dev.*, 1959 |
| Classes d’équivalence, minimisation | `equivalence_classes()`, `minimize()` | J. Myhill, 1957 ; A. Nerode, *Proc. AMS*, 1958 |
| Minimisation par double renversement | `brzozowski_minimize()` | J. A. Brzozowski, 1962 |
| Expression → NFA | `ExtendedNFA.from_regex()` | K. Thompson, *Commun. ACM*, 1968 |
| Dérivées d’expressions | `Regex.derivative()`, `Regex.to_dfa()` | J. A. Brzozowski, *J. ACM*, 1964 |
| Automate → expression par élimination d’états | `to_regex()` | J. A. Brzozowski, E. J. McCluskey, *IEEE Trans. Electron. Comput.*, 1963 |
| Équations de langages | `solve_arden()`, `to_regex_arden()` | D. N. Arden, 1961 |

Ouvrage de référence général : J. E. Hopcroft, R. Motwani, J. D. Ullman, *Introduction to Automata Theory, Languages, and Computation*, 3ᵉ éd., Addison-Wesley, 2006.

## 7. Documentation et développement

La **[documentation de référence en PDF](https://github.com/Optimusp-prime/Automatix/releases/latest/download/Automatix-Documentation-de-reference.pdf)** (155 pages, jointe à chaque [release](https://github.com/Optimusp-prime/Automatix/releases)) décrit chaque classe, méthode et commande avec un exemple exécutable, sa sortie réelle, son algorithme et son coût, et relie les 62 objectifs du sujet aux fiches correspondantes.

La **[vidéo de présentation](https://github.com/Optimusp-prime/Automatix/releases/latest/download/DIALLO_Boubacar.mp4)** (44 minutes, MP4, 176 Mo) présente le contexte du projet, démontre les fonctionnalités en les exécutant et commente les résultats ; une copie du fichier est jointe à la [release](https://github.com/Optimusp-prime/Automatix/releases/latest).

La **[documentation en ligne](https://optimusp-prime.github.io/Automatix/)** rassemble l’introduction, les guides et les références du projet :

- [Exemples d’utilisation](docs/EXAMPLES.md) : vingt démonstrations, des parcours aux conversions et aux exports ;
- [Animation vidéo](docs/VIDEO_ANIMATION.md) : rendu d’un mot accepté ou refusé ;
- [Exécutions acceptantes des NFA](docs/ACCEPTING_RUNS.md) : énumération et comptage des parcours ;
- [Automates par dérivées de regex](docs/DERIVATIVE_DFA.md) : construction et limites ;
- [Décisions d’architecture](docs/decisions/README.md) : choix de conception et de compatibilité.

Le dossier [`web/`](web/) contient un éditeur web expérimental de DFA (API FastAPI et interface React) : dessin, validation et conversions d’expressions régulières. Son installation et son lancement sont décrits dans [`web/README.md`](web/README.md).

| Dossier | Contenu |
| --- | --- |
| `automata_extensions/` | code de l’extension (classes et mixins) |
| `tests/` | tests `pytest` |
| `notebooks/` | notebook de démonstration |
| `web/` | éditeur web de DFA (FastAPI et React) |
| `docs/` | suivi d’implémentation, décisions d’architecture, site MkDocs |

Pour lancer les tests et consulter le site localement :

```bash
python -m pip install -e ".[dev,docs]"
python -m pytest
python -m mkdocs serve
```

Les tests de rendu nécessitent les outils externes indiqués plus haut. Un correctif de compatibilité appliqué à l’exécution est documenté dans [l’ADR sur `cached_method`](docs/decisions/ADR-0025-cached-method-runtime-patch.md). Avant de contribuer, consultez les [règles du projet](AGENTS.md).

## 8. Crédits et licence

Automatix est construit sur **[automata-lib](https://github.com/caleb531/automata)**, bibliothèque Python d’automates créée par **Caleb Evans** et distribuée sous licence MIT. Automatix en hérite les classes `DFA`, `NFA` et `GNFA` sans modifier leur code, et conserve sa licence.

Le projet est distribué sous **licence MIT** : voir le fichier [`LICENSE`](LICENSE), qui reproduit aussi la notice de licence d’origine d’automata-lib.

Projet réalisé par **Diallo Boubacar** dans le cadre de la licence informatique, sur un sujet proposé par M. Kany François.
