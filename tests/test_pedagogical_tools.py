"""Public examples for comparison, derivation diagrams and regex queries."""

from xml.etree import ElementTree

import pytest
from automata.base.exceptions import SymbolMismatchError

from automata_extensions.fa import ExtendedDFA
from automata_extensions.grammar import Grammar
from automata_extensions.regex import Regex


@pytest.mark.parametrize(("left", "right", "expected"), [
    ("a*", "aa*", ""), ("a|ab", "a", "ab"), ("a|b", "b|a", None),
])
def test_shortest_witness(left, right, expected):
    def build(expression):
        return Regex(expression, input_symbols={"a", "b"}).to_dfa()

    first, second = build(left), build(right)
    assert first.separating_word(second) == expected
    assert second.separating_word(first) == expected
    if expected is not None:
        assert first.accepts(expected) != second.accepts(expected)


def test_partial_dfa_witness():
    def build(finals):
        return ExtendedDFA(
            states={0, 1}, input_symbols={"a", "b"}, initial_state=0,
            final_states=finals, transitions={0: {"b": 1}, 1: {}},
            allow_partial=True,
        )

    assert build({1}).separating_word(build(set())) == "b"
    assert build({1}).separating_word(build({1}).complete()) is None


def test_incompatible_alphabets():
    with pytest.raises(SymbolMismatchError):
        Regex("a").to_dfa().separating_word(Regex("b").to_dfa())


def test_derivation_tree_structure_and_svg():
    grammar = Grammar(
        terminals={"a", "b"}, nonterminals={"S", "<A>"}, start_symbol="S",
        productions={("S", "ab", "<A>"), ("<A>", "", None)},
    )
    tree = grammar.derivation_tree("ab")
    dot = tree.to_dot()
    for edge in ("0 -> 1", "0 -> 2", "0 -> 3", "3 -> 4"):
        assert edge in dot
    svg = ElementTree.fromstring(tree.to_svg())
    labels = [node.text for node in svg.findall(".//{*}text")]
    assert sorted(labels) == sorted(["S", "a", "b", "<A>", "ε"])


def test_unit_production_has_no_spurious_epsilon_leaf():
    tree = Grammar(
        terminals={"a"}, nonterminals={"S", "A"}, start_symbol="S",
        productions={("S", "", "A"), ("A", "a", None)},
    ).derivation_tree("a")
    assert "ε" not in tree.to_dot()
    assert tree.to_dot().count(" -> ") == 2


@pytest.mark.parametrize(("expression", "nullable"), [
    ("()", True), ("a", False), ("a*", True), ("a*b", False), ("a|()", True),
])
def test_nullable(expression, nullable):
    assert Regex(expression).nullable() is nullable


def test_simplify_is_immutable_idempotent_and_preserves_alphabet():
    source = Regex("b|a|b", input_symbols={"a", "b", "c"})
    before = str(source)
    result = source.simplify()
    assert str(result) == "a|b"
    assert str(source) == before
    assert result.simplify() == result
    assert result.to_dfa().input_symbols == {"a", "b", "c"}
    assert source.to_dfa().is_equivalent(result.to_dfa())
    empty = Regex("a").derivative("b").simplify()
    assert not empty.nullable()
    assert empty.to_dfa().is_empty()
