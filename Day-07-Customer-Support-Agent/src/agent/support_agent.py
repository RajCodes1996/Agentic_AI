
from src.services.ticket_classifier import TicketClassifier
from src.services.ticket_analyzer import TicketAnalyzer
from src.services.response_generator import ResponseGenerator
from src.services.ticket_service import TicketService


class SupportAgent:
    """Orchestrate the AI customer support workflow."""

    def __init__(self, db, llm_client):
        self.classifier = TicketClassifier(llm_client)
        self.analyzer = TicketAnalyzer(llm_client)
        self.response_generator = ResponseGenerator(llm_client)
        self.ticket_service = TicketService(db)

    def process_ticket(
        self,
        customer_name: str,
        customer_email: str,
        subject: str,
        description: str
    ) -> dict:

        if not customer_name or not customer_name.strip():
            raise ValueError("Customer name cannot be empty.")

        if not customer_email or not customer_email.strip():
            raise ValueError("Customer email cannot be empty.")

        if not subject or not subject.strip():
            raise ValueError("Ticket subject cannot be empty.")

        if not description or not description.strip():
            raise ValueError("Ticket description cannot be empty.")

        try:
            category = self.classifier.classify(
                subject, description
            )

            analysis = self.analyzer.analyze(
                subject, description
            )

            response = self.response_generator.generate(
                subject=subject,
                description=description,
                category=category,
                sentiment=analysis["sentiment"],
                priority=analysis["priority"]
            )

            ticket = self.ticket_service.create_ticket(
                customer_name=customer_name,
                customer_email=customer_email,
                subject=subject,
                description=description,
                category=category,
                sentiment=analysis["sentiment"],
                priority=analysis["priority"],
                ai_response=response
            )

            return {
                "success": True,
                "ticket_id": ticket.id,
                "category": category,
                "sentiment": analysis["sentiment"],
                "priority": analysis["priority"],
                "department": ticket.assigned_department,
                "response": response,
                "status": ticket.status,
                "error": None
            }

        except Exception:
            return {
                "success": False,
                "ticket_id": None,
                "category": None,
                "sentiment": None,
                "priority": None,
                "department": None,
                "response": None,
                "status": None,
                "error": "Ticket processing failed. Please try again."
            }
