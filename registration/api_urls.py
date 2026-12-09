from django.urls import path
from . import api_views

urlpatterns = [
    path(
        "items/",
        api_views.api_item_list,
        name="api_item_list",
    ),
    path(
        "items/<int:pk>/claim/",
        api_views.api_item_claim,
        name="api_item_claim",
    ),
]
