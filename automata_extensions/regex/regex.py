"""Immutable regular expressions and Brzozowski symbol derivatives."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, AbstractSet

from automata.base.exceptions import InvalidRegexError

from automata_extensions.regex import _ast

if TYPE_CHECKING:
    from automata_extensions.fa import ExtendedDFA


_UNSUPPORTED = frozenset("+?&^.[]{}\\")


class _Parser:
    """Recursive-descent parser for union, concatenation and star."""

    def __init__(self, expression: str, input_symbols: frozenset[str] | None):
        self.expression = expression
        self.input_symbols = input_symbols
        self.position = 0
        self.literals: set[str] = set()

    def parse(self) -> _ast.Node:
        if not self.expression:
            return _ast.EPSILON
        result = self._union()
        if self.position != len(self.expression):
            raise InvalidRegexError(
                f"Unexpected character at position {self.position}"
            )
        return result

    def _union(self) -> _ast.Node:
        left = self._concatenation()
        while self._peek() == "|":
            self.position += 1
            left = _ast.union(left, self._concatenation())
        return left

    def _concatenation(self) -> _ast.Node:
        if self._peek() in (None, ")", "|"):
            raise InvalidRegexError(
                f"Missing expression at position {self.position}"
            )
        left = self._postfix()
        while self._peek() not in (None, ")", "|"):
            left = _ast.concatenate(left, self._postfix())
        return left

    def _postfix(self) -> _ast.Node:
        value = self._atom()
        while self._peek() == "*":
            self.position += 1
            value = _ast.star(value)
        return value

    def _atom(self) -> _ast.Node:
        character = self._peek()
        if character is None:
            raise InvalidRegexError("Unexpected end of regular expression")
        if character == "(":
            self.position += 1
            if self._peek() == ")":
                self.position += 1
                return _ast.EPSILON
            value = self._union()
            if self._peek() != ")":
                raise InvalidRegexError("Unmatched opening parenthesis")
            self.position += 1
            return value
        if character in _UNSUPPORTED:
            raise InvalidRegexError(
                f"Unsupported regex syntax {character!r} at position {self.position}"
            )
        if character in ("*", "|", ")"):
            raise InvalidRegexError(
                f"Unexpected operator {character!r} at position {self.position}"
            )
        if self.input_symbols is not None and character not in self.input_symbols:
            raise InvalidRegexError(
                f"Literal {character!r} is not in input_symbols"
            )
        self.position += 1
        self.literals.add(character)
        return _ast.Literal(character)

    def _peek(self) -> str | None:
        if self.position == len(self.expression):
            return None
        return self.expression[self.position]


@dataclass(frozen=True, slots=True, init=False)
class Regex:
    """An immutable classical regular expression.

    Parameters
    ----------
    expression : str
        Expression using literals, ``|``, implicit concatenation, ``*`` and
        parentheses. ``""`` and ``()`` denote epsilon.
    input_symbols : AbstractSet[str] | None, optional
        Explicit single-character alphabet. If omitted, literal characters
        in the expression form the alphabet.

    Raises
    ------
    InvalidRegexError
        If the expression is malformed, uses unsupported syntax, or contains
        a literal outside the explicit single-character alphabet.

    Complexity
    ----------
    Parsing visits the input once and allocates O(n) AST nodes for an
    expression of length n. Structural normalization may compare subtrees,
    so its worst-case cost can exceed O(n).

    References
    ----------
    Professor requirement #49; the classical rational-expression grammar.
    This is not an automata-lib Regex subclass.
    """

    _root: _ast.Node
    _symbols: frozenset[str]

    @classmethod
    def _from_ast(cls, root: _ast.Node, symbols: AbstractSet[str]) -> Regex:
        """Construct a fresh immutable value from a trusted private AST."""
        result = object.__new__(cls)
        object.__setattr__(result, "_root", root)
        object.__setattr__(result, "_symbols", frozenset(symbols))
        return result

    def __init__(
        self,
        expression: str,
        *,
        input_symbols: AbstractSet[str] | None = None,
    ) -> None:
        if not isinstance(expression, str):
            raise TypeError("expression must be a string")
        symbols = None if input_symbols is None else frozenset(input_symbols)
        if symbols is not None and any(
            not isinstance(symbol, str) or len(symbol) != 1
            for symbol in symbols
        ):
            raise InvalidRegexError("input_symbols must contain single characters")
        parser = _Parser(expression, symbols)
        root = parser.parse()
        object.__setattr__(self, "_root", root)
        object.__setattr__(
            self, "_symbols", symbols if symbols is not None else frozenset(parser.literals)
        )

    def nullable(self) -> bool:
        """Return whether the expression accepts the empty word.

        Complexity
        ----------
        O(n) time and O(h) stack space for n nodes and AST height h.
        """
        return _ast.nullable(self._root)

    def simplify(self) -> Regex:
        """Return an immutable normalized expression over the same alphabet.

        Flatten unions and concatenations, order and deduplicate union
        terms, and apply the existing empty-language, epsilon and star laws.

        Complexity
        ----------
        O(n + C) time, where C covers repeated flattening, structural
        hashing, comparison, sorting and rebuilding across all subtrees.
        """
        from automata_extensions.regex._derivative_dfa import _normalize

        return self._from_ast(_normalize(self._root), self._symbols)

    def derivative(self, symbol: str) -> Regex:
        """Return the Brzozowski derivative by one character.

        Structural recursion applies the union, concatenation and star
        derivative rules, with nullable tests and small normalization
        identities. The source expression is unchanged.

        Parameters
        ----------
        symbol : str
            A single input character, not a word.

        Returns
        -------
        Regex
            A fresh immutable expression for the left quotient by ``symbol``.
            An unknown character gives the internal empty language.

        Raises
        ------
        ValueError
            If ``symbol`` is empty or contains more than one character.
        TypeError
            If ``symbol`` is not a string.

        Complexity
        ----------
        Let n be the number of nodes in the input AST, h its depth, and C
        the total nodes examined by repeated nullable checks and structural
        equality tests during this call. Time is O(n + C); new AST nodes
        and recursion stack use O(n + h) auxiliary space. Existing AST
        subtrees are shared. Repeated derivatives can grow the expression.

        References
        ----------
        Professor requirement #49. ``L(D_a(R)) = a⁻¹ L(R)``, the one-symbol
        case of the left quotient in requirement #47.
        """
        if not isinstance(symbol, str):
            raise TypeError("symbol must be a string")
        if len(symbol) != 1:
            raise ValueError("derivative requires exactly one character")
        result = object.__new__(type(self))
        object.__setattr__(result, "_root", _ast.derivative(self._root, symbol))
        object.__setattr__(result, "_symbols", self._symbols)
        return result

    def to_dfa(self) -> ExtendedDFA:
        """Construct a complete DFA by exploring normalized derivatives.

        Breadth-first expansion computes ``state.derivative(symbol)`` for
        each reachable regex and each character of this expression's stored
        alphabet. A state is final exactly when its expression is nullable.
        The empty-language derivative is a rejecting sink when reachable.
        No Thompson construction, subset conversion or language-equivalence
        oracle is used. The source Regex remains immutable and unchanged.

        Returns
        -------
        ExtendedDFA
            Fresh complete DFA whose states are immutable Regex values for
            normalized derivatives. Union is canonical modulo associativity,
            commutativity and idempotence; basic epsilon/empty identities and
            concatenation associativity also apply. Syntactically different
            but language-equivalent states can remain: minimality is not
            promised. Existing ``minimize()`` may be used afterwards.

        Raises
        ------
        RecursionError
            If recursive AST operations exceed Python's recursion limit.
            Accepted syntax/alphabet are the existing Regex constructor's
            classical, single-character contracts; no new parser is added.

        Complexity
        ----------
        For R discovered normalized states and s alphabet symbols, the graph
        has R*s edges. Total time is O(s log s + R*s + C + V), where C includes
        all derivative, normalization, structural ordering/hashing/equality
        and nullability work, and V is DFA construction/validation. Space is
        O(R*(s+1) + S + W + V_space), where S is retained AST storage and W
        bounds temporary AST/normalization workspace. R and AST sizes can
        grow exponentially in input size; C is not a constant per edge.
        No persistent cache is populated.

        References
        ----------
        INF302 Enonce_TD.v04, exercise 51; ADR-0029. Brzozowski (1964),
        Derivatives of Regular Expressions; Owens, Reppy and Turon (2009),
        Regular-expression derivatives re-examined, section 4.1.
        """
        from automata_extensions.regex._derivative_dfa import _build_derivative_dfa

        return _build_derivative_dfa(self)

    def __str__(self) -> str:
        """Render the AST for display; ``∅`` is not a reparsable input token.

        Returns
        -------
        str
            Deterministic precedence-aware diagnostic expression.

        Complexity
        ----------
        O(output length) time and recursive stack space proportional to AST
        depth.

        References
        ----------
        Professor requirement #49; the private immutable AST renderer.
        """
        return _ast.render(self._root)
