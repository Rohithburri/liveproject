from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("create-order/", views.create_order, name="create_order"),
    path("payment-callback/", views.payment_callback, name="payment_callback"),
]