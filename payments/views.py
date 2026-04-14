from django.shortcuts import render

# Create your views here.
import razorpay
from django.conf import settings
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from .models import Payment


AMOUNT_RUPEES = 100
AMOUNT_PAISE = AMOUNT_RUPEES * 100


def home(request):
    return render(
        request,
        "payments/home.html",
        {
            "razorpay_key_id": settings.RAZORPAY_KEY_ID,
            "amount_rupees": AMOUNT_RUPEES,
        },
    )


def create_order(request):
    if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
        return render(
            request,
            "payments/payment_status.html",
            {
                "status": "Configuration error: Razorpay keys are missing.",
                "is_success": False,
            },
        )

    customer_name = "Sharan Kumar"
    customer_email = "sharankumar.cim@gmail.com"
    customer_contact = "8296595970"

    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )

    try:
        order_data = {
            "amount": AMOUNT_PAISE,
            "currency": "INR",
        }

        razorpay_order = client.order.create(data=order_data)

        payment = Payment.objects.create(
            customer_name=customer_name,
            customer_email=customer_email,
            customer_contact=customer_contact,
            amount=AMOUNT_PAISE,
            currency="INR",
            razorpay_order_id=razorpay_order["id"],
            status="created",
        )

        context = {
            "payment": payment,
            "razorpay_key_id": settings.RAZORPAY_KEY_ID,
            "amount_rupees": AMOUNT_RUPEES,
            "amount_paise": AMOUNT_PAISE,
            "customer_name": customer_name,
            "customer_email": customer_email,
            "customer_contact": customer_contact,
        }
        return render(request, "payments/home.html", context)

    except Exception as exc:
        return render(
            request,
            "payments/payment_status.html",
            {
                "status": f"Order creation failed: {str(exc)}",
                "is_success": False,
            },
        )


@csrf_exempt
def payment_callback(request):
    if request.method != "POST":
        return render(
            request,
            "payments/payment_status.html",
            {
                "status": "Invalid request method.",
                "is_success": False,
            },
        )

    razorpay_payment_id = request.POST.get("razorpay_payment_id")
    razorpay_order_id = request.POST.get("razorpay_order_id")
    razorpay_signature = request.POST.get("razorpay_signature")

    if not razorpay_payment_id or not razorpay_order_id or not razorpay_signature:
        return render(
            request,
            "payments/payment_status.html",
            {
                "status": "Missing payment details.",
                "is_success": False,
            },
        )

    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )

    try:
        payment = Payment.objects.get(razorpay_order_id=razorpay_order_id)
    except Payment.DoesNotExist:
        return render(
            request,
            "payments/payment_status.html",
            {
                "status": "Payment record not found.",
                "is_success": False,
            },
        )

    params_dict = {
        "razorpay_order_id": razorpay_order_id,
        "razorpay_payment_id": razorpay_payment_id,
        "razorpay_signature": razorpay_signature,
    }

    try:
        client.utility.verify_payment_signature(params_dict)

        payment.razorpay_payment_id = razorpay_payment_id
        payment.razorpay_signature = razorpay_signature
        payment.status = "success"
        payment.save()

        return render(
            request,
            "payments/payment_status.html",
            {
                "status": "Payment successful.",
                "is_success": True,
                "payment_id": razorpay_payment_id,
                "order_id": razorpay_order_id,
                "amount": "₹100",
            },
        )

    except Exception:
        payment.razorpay_payment_id = razorpay_payment_id
        payment.razorpay_signature = razorpay_signature
        payment.status = "failed"
        payment.save()

        return render(
            request,
            "payments/payment_status.html",
            {
                "status": "Payment verification failed.",
                "is_success": False,
                "payment_id": razorpay_payment_id,
                "order_id": razorpay_order_id,
                "amount": "₹100",
            },
        )