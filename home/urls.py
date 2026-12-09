from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_redirect, name="home"),
    path("dynamic-form/", views.dynamic_form, name="dynamic_form"),
]
