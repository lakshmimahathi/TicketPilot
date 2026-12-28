

import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from main import run_ticket_agent


# Configure request logging
logging.basicConfig(
    filename="ticketpilot.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

app = FastAPI(title="TicketPilot API")


class TicketRequest(BaseModel):

    ticket_id: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    body: str = Field(min_length=1)
    customer_email: str = ""
    order_id: str = ""

    @field_validator("subject", "body")
    @classmethod
    def validate_text(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty")

        return value


@app.post("/triage")
def triage_ticket(ticket: TicketRequest):

    try:
        result = run_ticket_agent(ticket.model_dump())

        if result is None:
            raise RuntimeError("Agent did not produce a result")

        # Log successful request
        logger.info(
            "ticket_id=%s | category=%s | tools_called=%s | escalated=%s",
            ticket.ticket_id,
            result["category"],
            ",".join(result["tools_used"]),
            result.get("escalated", False)
        )

        return {
            "ticket_id": ticket.ticket_id,
            "category": result["category"],
            "reply": result["reply"],
            "tools_used": result["tools_used"],
            "escalated": result.get("escalated", False),
            "confidence": result.get("confidence")
        }

    except Exception as error:

        logger.exception(
            "Ticket processing failed for ticket_id=%s",
            ticket.ticket_id
        )

        raise HTTPException(
            status_code=502,
            detail=f"Ticket processing failed: {str(error)}"
        )
