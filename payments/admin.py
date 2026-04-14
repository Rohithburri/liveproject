from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "razorpay_order_id",
        "razorpay_payment_id",
        "amount",
        "currency",
        "status",
        "created_at",
    )
    search_fields = ("razorpay_order_id", "razorpay_payment_id", "customer_name", "customer_email")
    list_filter = ("status", "currency", "created_at")