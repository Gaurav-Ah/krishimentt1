from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import validate_email
from django.utils.html import escape
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from api.models import Equipment, Inquiry, Notification
from api.utils.email import send_transactional_email


@api_view(['POST'])
@permission_classes([AllowAny])
def buy_equipment(request):
    raw_equipment_id = request.data.get('equipment_id')
    buyer_name = (request.data.get('buyer_name') or '').strip()
    buyer_email = (request.data.get('buyer_email') or '').strip()
    buyer_phone = (request.data.get('buyer_phone') or '').strip()
    message = (request.data.get('message') or '').strip()

    if not raw_equipment_id or not buyer_name or not buyer_email or not message:
        return Response(
            {'detail': 'equipment_id, buyer_name, buyer_email, and message are required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        equipment_id = int(raw_equipment_id)
    except (TypeError, ValueError):
        return Response(
            {'detail': 'Invalid equipment_id.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        validate_email(buyer_email)
    except DjangoValidationError:
        return Response(
            {'detail': 'Invalid buyer_email address.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        equipment = Equipment.objects.select_related('seller').get(id=equipment_id)
    except Equipment.DoesNotExist:
        return Response({'detail': 'Equipment not found'}, status=status.HTTP_404_NOT_FOUND)

    seller = equipment.seller

    inquiry = Inquiry.objects.create(
        equipment=equipment,
        seller=seller,
        buyer_name=buyer_name,
        buyer_email=buyer_email,
        buyer_phone=buyer_phone,
        message=message,
    )

    Notification.objects.create(
        user=seller,
        title=f"New inquiry for {equipment.title}",
        message=f"{buyer_name} is interested in {equipment.title}.",
        equipment=equipment,
        inquiry=inquiry,
        buyer_name=buyer_name,
        buyer_email=buyer_email,
        buyer_phone=buyer_phone,
    )

    html_message = f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <h2 style="color: #2a9d8f;">New Equipment Inquiry Received</h2>
        <p>Dear {escape(seller.first_name or seller.username)},</p>
        <p>You have received a new inquiry for your equipment listing on <strong>Krishiment</strong>.</p>
        <p><strong>Equipment:</strong> {escape(equipment.title)}<br>
           <strong>Buyer Name:</strong> {escape(buyer_name)}<br>
           <strong>Email:</strong> {escape(buyer_email)}<br>
           <strong>Phone:</strong> {escape(buyer_phone or 'Not provided')}</p>
        <p><strong>Message from Buyer:</strong><br>{escape(message)}</p>
        <p>Best regards,<br><strong>Krishiment Team</strong></p>
    </body>
    </html>
    """

    email_sent = send_transactional_email(
        to=seller.email,
        subject=f"New inquiry for your equipment: {equipment.title}",
        html=html_message,
        text=f"New inquiry for {equipment.title} from {buyer_name} ({buyer_email}): {message}",
        reply_to=buyer_email,
    )

    return Response(
        {
            'detail': 'Inquiry sent successfully',
            'inquiry_id': inquiry.id,
            'email_sent': email_sent,
        },
        status=status.HTTP_200_OK,
    )
