import os
import smtplib
from io import BytesIO
from email.message import EmailMessage

from dotenv import load_dotenv
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

load_dotenv()

GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")


# ==========================================
# 1. GENERATE PDF TICKET
# ==========================================

def generate_ticket_pdf(booking):

    pdf_buffer = BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TicketTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.darkblue,
        fontSize=22,
        spaceAfter=15
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=11,
        textColor=colors.grey
    )

    elements = []

    # Ticket heading
    elements.append(
        Paragraph("BOOKMATE AI", title_style)
    )

    elements.append(
        Paragraph(
            "OFFICIAL BOOKING CONFIRMATION",
            subtitle_style
        )
    )

    elements.append(Spacer(1, 25))

    # Booking information
    booking_details = [
        ["Booking ID", str(booking.get("booking_id", ""))],
        ["Passenger Name", str(booking.get("passenger_name", ""))],
        ["Email", str(booking.get("email", ""))],
        ["Transport", str(booking.get("transport_type", "")).upper()],
        ["From", str(booking.get("source", ""))],
        ["To", str(booking.get("destination", ""))],
        ["Travel Date", datetime.strptime(str(booking.get("travel_date", "")), "%Y-%m-%d").strftime("%d %B %Y")],
        ["Number of Seats", str(booking.get("seats", ""))],
        ["Total Fare", f"Rs. {booking.get('fare', 0)}"],
        ["Booking Status", str(booking.get("status", "Confirmed"))]
    ]

    table = Table(
        booking_details,
        colWidths=[55 * mm, 100 * mm]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.lightblue),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.black),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 10),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ])
    )

    elements.append(table)

    elements.append(Spacer(1, 30))

    elements.append(
        Paragraph(
            "Thank you for choosing BookMate AI!",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            "Please keep this ticket for your travel reference. "
            "Have a safe journey!",
            styles["Normal"]
        )
    )

    # Generate PDF
    document.build(elements)

    pdf_buffer.seek(0)

    return pdf_buffer.getvalue()


# ==========================================
# 2. SEND BOOKING EMAIL WITH PDF
# ==========================================

def send_booking_email(to_email, booking):

    if not GMAIL_ADDRESS or not GMAIL_APP_PASSWORD:
        raise ValueError(
            "Gmail settings are missing from .env"
        )

    # Generate PDF ticket
    pdf_data = generate_ticket_pdf(booking)

    message = EmailMessage()

    message["Subject"] = (
        "BookMate AI - Booking Confirmation and E-Ticket"
    )

    message["From"] = GMAIL_ADDRESS
    message["To"] = to_email

    # Email body
    body = f"""
Hello {booking.get('passenger_name', 'Passenger')},

Your booking has been confirmed successfully!

BOOKING DETAILS
-------------------------
Booking ID: {booking.get('booking_id', '')}
Transport: {booking.get('transport_type', '')}
From: {booking.get('source', '')}
To: {booking.get('destination', '')}
Travel Date: {datetime.strptime(str(booking.get('travel_date', '')), '%Y-%m-%d').strftime('%d %B %Y')}
Seats: {booking.get('seats', '')}
Total Fare: Rs. {booking.get('fare', '')}
Status: Confirmed

Your PDF ticket is attached to this email.

Thank you for choosing BookMate AI!

Have a safe journey.

Regards,
BookMate AI Team
"""

    message.set_content(body)

    # Attach PDF ticket
    booking_id = booking.get("booking_id", "ticket")

    message.add_attachment(
        pdf_data,
        maintype="application",
        subtype="pdf",
        filename=f"{booking_id}_ticket.pdf"
    )

    # Send email through Gmail SMTP
    with smtplib.SMTP("smtp.gmail.com", 587) as server:

        server.starttls()

        server.login(
            GMAIL_ADDRESS,
            GMAIL_APP_PASSWORD
        )

        server.send_message(message)

    return (
        "Booking confirmation email with PDF ticket "
        "sent successfully!"
    )
