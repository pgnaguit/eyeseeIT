from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class FoundItem(models.Model):
    STATUS_UNCLAIMED = "Unclaimed"
    STATUS_CLAIMED = "Claimed"
    STATUS_CHOICES = [
        (STATUS_UNCLAIMED, "Unclaimed"),
        (STATUS_CLAIMED, "Claimed"),
    ]

    item_name = models.CharField(max_length=120)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="found_items",
    )
    description = models.TextField(blank=True)
    location_found = models.CharField(max_length=150)
    date_found = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_UNCLAIMED,
    )
    reported_by = models.CharField(max_length=100, blank=True)
    claimed_by = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_found", "-id"]

    def __str__(self):
        return f"{self.item_name} ({self.status})"
