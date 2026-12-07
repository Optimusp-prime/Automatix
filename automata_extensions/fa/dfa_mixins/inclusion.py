"""DFA language inclusion via an empty intersection with the complement."""

from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from automata.fa.fa import FAStateT
    from automata_extensions.fa.dfa import ExtendedDFA


class InclusionMixin:
    """Decide DFA language inclusion and equivalence by composition."""

    def is_included_in(self, other: ExtendedDFA) -> bool:
        """Return whether every word accepted by this DFA is accepted by other.

        The criterion is ``L(self) ∩ complement(L(other)) = ∅``. The method
        composes complement, lazy product and empty-language analysis rather
        than enumerating words or changing either operand.

        Parameters
        ----------
        other : ExtendedDFA
            DFA whose language is proposed to contain this DFA's language.

        Returns
        -------
        bool
            True exactly when ``L(self)`` is a subset of ``L(other)``.

        Raises
        ------
        SymbolMismatchError
            If the two DFA input alphabets differ, as in ``product``.

        Complexity
        ----------
        O((|Q1| + |Q2| + R) × |Sigma| + V) expected time and
        O((|Q2| + R) × |Sigma| + M) auxiliary space. R is the number of
        reachable product pairs (including any implicit trap), while V/M
        cover upstream completion, product construction and validation.
        State hashing and the final-state predicate are assumed O(1).

        References
        ----------
        Professor requirement #24 and the supplied mature InclusionMixin
        example. The source PDFs were not accessed.
        """
        left = cast("ExtendedDFA", self)
        other_complement = other.complement()
        witness_automaton = left.product(
            other_complement,
            is_final=lambda left_state, right_state: (
                left_state in left.final_states
                and right_state in other_complement.final_states
            ),
        )
        return witness_automaton.is_empty()

    def is_equivalent(self, other: ExtendedDFA) -> bool:
        """Return whether this DFA and another accept the same language.

        Language equality is mutual inclusion, independent of state names
        or transition-table structure. Both operands remain unchanged.

        Parameters
        ----------
        other : ExtendedDFA
            DFA whose language is compared with this DFA's language.

        Returns
        -------
        bool
            True exactly when both languages contain the same words.

        Raises
        ------
        SymbolMismatchError
            If the input alphabets differ, as in ``is_included_in``.

        Complexity
        ----------
        At most two inclusion checks: O((|Q1| + |Q2| + R) × |Sigma| + V)
        expected time and O((|Q1| + |Q2| + R) × |Sigma| + M) peak
        auxiliary space. R bounds reachable product pairs in either
        direction; V/M include completion and constructor validation.

        References
        ----------
        Professor requirement #25: language equality by mutual inclusion.
        """
        left = cast("ExtendedDFA", self)
        return left.is_included_in(other) and other.is_included_in(left)

    def separating_word(self, other: ExtendedDFA) -> str | None:
        """Find a shortest word accepted by exactly one operand.

        Parameters
        ----------
        other : ExtendedDFA
            DFA over the same alphabet.

        Returns
        -------
        str or None
            A shortest witness (possibly the empty string), or None for
            equivalent languages. Ties may return any shortest witness.

        Raises
        ------
        SymbolMismatchError
            If the alphabets differ.

        Complexity
        ----------
        O(R * (1 + |Σ|)) expected time and space for the reachable
        symmetric-difference product with R states, including its BFS.
        """
        left = cast("ExtendedDFA", self)
        difference = left.symmetric_difference(other, minify=False)
        start = difference.initial_state
        pending = deque([start])
        parents: dict[FAStateT, tuple[FAStateT, str] | None] = {start: None}
        while pending:
            state = pending.popleft()
            if state in difference.final_states:
                letters = []
                while (step := parents[state]) is not None:
                    state, symbol = step
                    letters.append(symbol)
                return "".join(reversed(letters))
            for symbol, target in difference.transitions.get(state, {}).items():
                if target not in parents:
                    parents[target] = (state, symbol)
                    pending.append(target)
        return None
