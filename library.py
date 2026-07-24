"""
Gestion de Bibliotheque
Systeme complet de gestion de livres et d'utilisateurs en Python :
programmation orientee objet, structures de donnees, gestion des emprunts
et retours, avec des regles metier simples (quota d'emprunts, penalites de
retard).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from enum import Enum
from typing import Optional


class BookNotAvailableError(Exception):
    """Raised when trying to borrow a book that has no copy available."""


class BorrowLimitExceededError(Exception):
    """Raised when a user tries to borrow more books than their quota allows."""


class BookNotBorrowedError(Exception):
    """Raised when trying to return a book the user hasn't borrowed."""


class MembershipType(Enum):
    STUDENT = "student"
    STAFF = "staff"
    GUEST = "guest"


# Maximum number of books a member can have borrowed at the same time,
# depending on their membership type.
BORROW_QUOTA = {
    MembershipType.STUDENT: 3,
    MembershipType.STAFF: 5,
    MembershipType.GUEST: 1,
}

LOAN_DURATION_DAYS = 14
LATE_FEE_PER_DAY = 0.20  # currency units per day late


@dataclass
class Book:
    isbn: str
    title: str
    author: str
    total_copies: int
    available_copies: int = field(init=False)

    def __post_init__(self):
        self.available_copies = self.total_copies

    def is_available(self) -> bool:
        return self.available_copies > 0

    def __repr__(self) -> str:
        return f"<Book {self.title!r} by {self.author} ({self.available_copies}/{self.total_copies} available)>"


@dataclass
class Loan:
    isbn: str
    borrowed_on: date
    due_date: date
    returned_on: Optional[date] = None

    def is_late(self, as_of: Optional[date] = None) -> bool:
        as_of = as_of or date.today()
        end_date = self.returned_on or as_of
        return end_date > self.due_date

    def late_fee(self, as_of: Optional[date] = None) -> float:
        as_of = as_of or date.today()
        end_date = self.returned_on or as_of
        days_late = (end_date - self.due_date).days
        return round(max(days_late, 0) * LATE_FEE_PER_DAY, 2)


@dataclass
class Member:
    member_id: str
    name: str
    membership_type: MembershipType
    loans: list[Loan] = field(default_factory=list)

    def active_loans(self) -> list[Loan]:
        return [loan for loan in self.loans if loan.returned_on is None]

    def borrow_quota(self) -> int:
        return BORROW_QUOTA[self.membership_type]

    def can_borrow(self) -> bool:
        return len(self.active_loans()) < self.borrow_quota()

    def outstanding_fees(self, as_of: Optional[date] = None) -> float:
        return round(sum(loan.late_fee(as_of) for loan in self.loans), 2)


class Library:
    """Central catalog: owns all books and members, and enforces borrowing rules."""

    def __init__(self, name: str):
        self.name = name
        self.books: dict[str, Book] = {}
        self.members: dict[str, Member] = {}

    # --- Catalog management -------------------------------------------------

    def add_book(self, isbn: str, title: str, author: str, copies: int = 1) -> Book:
        if isbn in self.books:
            book = self.books[isbn]
            book.total_copies += copies
            book.available_copies += copies
            return book
        book = Book(isbn=isbn, title=title, author=author, total_copies=copies)
        self.books[isbn] = book
        return book

    def register_member(self, member_id: str, name: str,
                         membership_type: MembershipType = MembershipType.STUDENT) -> Member:
        if member_id in self.members:
            raise ValueError(f"Member id {member_id!r} already registered")
        member = Member(member_id=member_id, name=name, membership_type=membership_type)
        self.members[member_id] = member
        return member

    # --- Borrowing / returning -----------------------------------------------

    def borrow_book(self, member_id: str, isbn: str, on: Optional[date] = None) -> Loan:
        member = self._get_member(member_id)
        book = self._get_book(isbn)
        on = on or date.today()

        if not book.is_available():
            raise BookNotAvailableError(f"No available copy of {book.title!r}")
        if not member.can_borrow():
            raise BorrowLimitExceededError(
                f"{member.name} has reached their borrow quota ({member.borrow_quota()})"
            )

        loan = Loan(isbn=isbn, borrowed_on=on, due_date=on + timedelta(days=LOAN_DURATION_DAYS))
        member.loans.append(loan)
        book.available_copies -= 1
        return loan

    def return_book(self, member_id: str, isbn: str, on: Optional[date] = None) -> Loan:
        member = self._get_member(member_id)
        book = self._get_book(isbn)
        on = on or date.today()

        for loan in member.active_loans():
            if loan.isbn == isbn:
                loan.returned_on = on
                book.available_copies += 1
                return loan

        raise BookNotBorrowedError(f"{member.name} has not borrowed {book.title!r}")

    # --- Queries --------------------------------------------------------------

    def available_books(self) -> list[Book]:
        return [book for book in self.books.values() if book.is_available()]

    def overdue_loans(self, as_of: Optional[date] = None) -> list[tuple[Member, Loan]]:
        as_of = as_of or date.today()
        result = []
        for member in self.members.values():
            for loan in member.active_loans():
                if loan.is_late(as_of):
                    result.append((member, loan))
        return result

    def _get_book(self, isbn: str) -> Book:
        if isbn not in self.books:
            raise KeyError(f"No book with ISBN {isbn!r} in the catalog")
        return self.books[isbn]

    def _get_member(self, member_id: str) -> Member:
        if member_id not in self.members:
            raise KeyError(f"No member with id {member_id!r}")
        return self.members[member_id]
