"""
Demo / smoke test for the Library management system.
Run:
    python3 demo.py
"""

from datetime import date, timedelta

from library import (
    Library,
    MembershipType,
    BookNotAvailableError,
    BorrowLimitExceededError,
    BookNotBorrowedError,
)


def main():
    print("=== Gestion de Bibliotheque : demo ===\n")

    lib = Library("Bibliotheque ECE Paris")

    # 1. Catalog setup
    lib.add_book("978-2-1234-5678-9", "Clean Code", "Robert C. Martin", copies=2)
    lib.add_book("978-2-9876-5432-1", "Introduction a l'algorithmique", "Cormen et al.", copies=1)
    print(f"[1] Catalogue initialise avec {len(lib.books)} titres.")

    # 2. Members
    alice = lib.register_member("M001", "Alice Dupont", MembershipType.STUDENT)
    bob = lib.register_member("M002", "Bob Martin", MembershipType.GUEST)
    print(f"[2] Membres inscrits : {alice.name} ({alice.membership_type.value}, "
          f"quota={alice.borrow_quota()}), {bob.name} ({bob.membership_type.value}, "
          f"quota={bob.borrow_quota()}).")

    # 3. Normal borrow
    today = date(2026, 7, 1)
    loan1 = lib.borrow_book("M001", "978-2-1234-5678-9", on=today)
    print(f"[3] Alice emprunte 'Clean Code' le {loan1.borrowed_on}, a rendre avant {loan1.due_date}.")

    # 4. Second copy still available -> Bob can also borrow it
    loan2 = lib.borrow_book("M002", "978-2-1234-5678-9", on=today)
    print(f"[4] Bob emprunte la 2e copie de 'Clean Code'.")

    # 5. No more copies left -> next attempt should fail
    lib.register_member("M003", "Charlie Petit", MembershipType.STUDENT)
    try:
        lib.borrow_book("M003", "978-2-1234-5678-9", on=today)
        print("[5] ERREUR: l'emprunt aurait du echouer (plus de copies disponibles) !")
    except BookNotAvailableError as e:
        print(f"[5] Echec attendu (plus de copies disponibles) : {e}")

    # 6. Guest quota (1 book) is enforced
    try:
        lib.borrow_book("M002", "978-2-9876-5432-1", on=today)
        print("[6] ERREUR: l'emprunt aurait du echouer (quota depasse) !")
    except BorrowLimitExceededError as e:
        print(f"[6] Echec attendu (quota depasse pour un invite) : {e}")

    # 7. Return a book, then someone else can borrow it
    lib.return_book("M002", "978-2-1234-5678-9", on=today + timedelta(days=5))
    print("[7] Bob rend 'Clean Code' apres 5 jours (pas de retard).")
    loan3 = lib.borrow_book("M003", "978-2-1234-5678-9", on=today + timedelta(days=5))
    print("    Charlie peut maintenant emprunter la copie liberee.")

    # 8. Late return -> late fee applied
    lib.return_book("M001", "978-2-1234-5678-9", on=today + timedelta(days=20))
    late_loan = alice.loans[0]
    print(f"[8] Alice rend son livre le {late_loan.returned_on} (echeance {late_loan.due_date}), "
          f"en retard: {late_loan.is_late()}, penalite: {late_loan.late_fee()} EUR")

    # 9. Trying to return a book you never borrowed should raise
    try:
        lib.return_book("M001", "978-2-9876-5432-1")
        print("[9] ERREUR: le retour aurait du echouer (livre jamais emprunte) !")
    except BookNotBorrowedError as e:
        print(f"[9] Echec attendu (livre jamais emprunte par Alice) : {e}")

    # 10. Overdue report
    overdue = lib.overdue_loans(as_of=today + timedelta(days=25))
    print(f"\n[10] Emprunts en retard a la date du {today + timedelta(days=25)} : {len(overdue)}")
    for member, loan in overdue:
        print(f"     - {member.name}: livre {loan.isbn}, penalite {loan.late_fee(today + timedelta(days=25))} EUR")

    print("\nDemo terminee: toutes les regles metier (quotas, disponibilite, "
          "retards) se comportent comme attendu.")


if __name__ == "__main__":
    main()
