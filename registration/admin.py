from django.contrib import admin
from .models import Category, FoundItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)


@admin.register(FoundItem)
class FoundItemAdmin(admin.ModelAdmin):
    list_display = (
        "item_name",
        "category",
        "location_found",
        "date_found",
        "status",
        "reported_by",
        "claimed_by",
    )
    search_fields = ("item_name", "location_found", "reported_by", "claimed_by")
    list_filter = ("status", "category", "date_found")
