
from database.models import Customer, Ticket


class TicketService:
    """Manage customer support tickets."""

    DEPARTMENT_MAPPING = {
        "billing": "Finance",
        "technical": "Technical Support",
        "account": "Account Support",
        "shipping": "Logistics",
        "general": "General Support",
    }

    def __init__(self, db):
        self.db = db

    def create_ticket(
        self,
        customer_name: str,
        customer_email: str,
        subject: str,
        description: str,
        category: str = "unclassified",
        sentiment: str = "neutral",
        priority: str = "medium",
        ai_response: str = None,
    ) -> Ticket:

        if not customer_name or not customer_name.strip():
            raise ValueError("Customer name cannot be empty.")

        if not customer_email or not customer_email.strip():
            raise ValueError("Customer email cannot be empty.")

        if not subject or not subject.strip():
            raise ValueError("Ticket subject cannot be empty.")

        if not description or not description.strip():
            raise ValueError("Ticket description cannot be empty.")

        if category not in self.DEPARTMENT_MAPPING and category != "unclassified":
            raise ValueError("Invalid ticket category.")

        if sentiment not in {"positive", "neutral", "negative"}:
            raise ValueError("Invalid sentiment.")

        if priority not in {"low", "medium", "high", "critical"}:
            raise ValueError("Invalid priority.")

        department = self.DEPARTMENT_MAPPING.get(
            category, "General Support"
        )

        with self.db.get_session() as session:
            customer = session.query(Customer).filter_by(
                email=customer_email.strip().lower()
            ).first()

            if not customer:
                customer = Customer(
                    name=customer_name.strip(),
                    email=customer_email.strip().lower()
                )
                session.add(customer)
                session.flush()

            ticket = Ticket(
                customer_id=customer.id,
                subject=subject.strip(),
                description=description.strip(),
                category=category,
                sentiment=sentiment,
                priority=priority,
                assigned_department=department,
                ai_response=ai_response,
            )

            session.add(ticket)
            session.flush()
            session.refresh(ticket)

            ticket_id = ticket.id

        return self.get_ticket(ticket_id)

    def get_ticket(self, ticket_id: int):
        with self.db.get_session() as session:
            return session.query(Ticket).filter_by(
                id=ticket_id
            ).first()

    def get_all_tickets(self):
        with self.db.get_session() as session:
            return session.query(Ticket).order_by(
                Ticket.created_at.desc()
            ).all()

    def update_status(self, ticket_id: int, status: str) -> bool:
        allowed_statuses = {
            "open", "in_progress", "resolved", "closed"
        }

        if status not in allowed_statuses:
            raise ValueError("Invalid ticket status.")

        with self.db.get_session() as session:
            ticket = session.query(Ticket).filter_by(
                id=ticket_id
            ).first()

            if not ticket:
                return False

            ticket.status = status
            return True
