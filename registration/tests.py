import json
from datetime import date
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Category, FoundItem


class LostAndFoundTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="staffuser",
            password="password123",
        )
        self.category = Category.objects.get(name="Electronics")
        self.other_category = Category.objects.get(name="Keys")
        self.item = FoundItem.objects.create(
            item_name="Black Earbuds",
            category=self.category,
            description="Wireless earbuds in black charging case",
            location_found="Library 2nd Floor",
            date_found=date(2026, 12, 1),
            status=FoundItem.STATUS_UNCLAIMED,
            reported_by="Juan Dela Cruz",
        )

    def test_models_and_relationship(self):
        self.assertEqual(str(self.category), "Electronics")
        self.assertEqual(str(self.item), "Black Earbuds (Unclaimed)")
        self.assertEqual(self.category.found_items.count(), 1)

    def test_restricted_pages_require_login(self):
        protected_urls = [
            reverse("item_list"),
            reverse("item_create"),
            reverse("item_update", args=[self.item.pk]),
            reverse("item_delete", args=[self.item.pk]),
            reverse("item_dashboard"),
        ]
        for url in protected_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn("/accounts/login/", response.url)

    def test_crud_operations_and_validation(self):
        self.client.login(username="staffuser", password="password123")

        # Read
        response = self.client.get(reverse("item_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Black Earbuds")

        # Create (invalid blank name)
        invalid_response = self.client.post(reverse("item_create"), {
            "item_name": "   ",
            "category": self.category.pk,
            "location_found": "Cafeteria",
            "date_found": "2026-12-02",
            "status": FoundItem.STATUS_UNCLAIMED,
        })
        self.assertEqual(invalid_response.status_code, 200)
        self.assertEqual(FoundItem.objects.count(), 1)

        # Create (valid)
        create_response = self.client.post(reverse("item_create"), {
            "item_name": "Silver Locker Key",
            "category": self.other_category.pk,
            "description": "Key with blue tag",
            "location_found": "Gymnasium",
            "date_found": "2026-12-03",
            "status": FoundItem.STATUS_UNCLAIMED,
            "reported_by": "Maria Santos",
            "claimed_by": "",
        })
        self.assertRedirects(create_response, reverse("item_list"))
        self.assertEqual(FoundItem.objects.count(), 2)

        # Update
        new_item = FoundItem.objects.get(item_name="Silver Locker Key")
        update_response = self.client.post(
            reverse("item_update", args=[new_item.pk]),
            {
                "item_name": "Silver Locker Key #12",
                "category": self.other_category.pk,
                "description": "Key with blue tag",
                "location_found": "Gymnasium",
                "date_found": "2026-12-03",
                "status": FoundItem.STATUS_CLAIMED,
                "reported_by": "Maria Santos",
                "claimed_by": "Pedro Reyes",
            },
        )
        self.assertRedirects(update_response, reverse("item_list"))
        new_item.refresh_from_db()
        self.assertEqual(new_item.status, FoundItem.STATUS_CLAIMED)
        self.assertEqual(new_item.claimed_by, "Pedro Reyes")

        # Dashboard counts
        dash_response = self.client.get(reverse("item_dashboard"))
        self.assertEqual(dash_response.status_code, 200)
        self.assertEqual(dash_response.context["total_items"], 2)
        self.assertEqual(dash_response.context["unclaimed_items"], 1)
        self.assertEqual(dash_response.context["claimed_items"], 1)

        # Delete
        delete_response = self.client.post(reverse("item_delete", args=[new_item.pk]))
        self.assertRedirects(delete_response, reverse("item_list"))
        self.assertEqual(FoundItem.objects.count(), 1)

    def test_api_endpoints_and_auth(self):
        api_list_url = reverse("api_item_list")
        api_claim_url = reverse("api_item_claim", args=[self.item.pk])

        # Unauthenticated requests return 401
        self.assertEqual(self.client.get(api_list_url).status_code, 401)
        self.assertEqual(self.client.post(api_claim_url).status_code, 401)

        # Authenticated GET /api/items/
        self.client.login(username="staffuser", password="password123")
        get_response = self.client.get(api_list_url)
        self.assertEqual(get_response.status_code, 200)
        data = get_response.json()
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["unclaimed_count"], 1)
        self.assertEqual(data["claimed_count"], 0)
        self.assertEqual(data["items"][0]["item_name"], "Black Earbuds")

        # Authenticated POST /api/items/
        post_response = self.client.post(
            api_list_url,
            data=json.dumps({
                "item_name": "Blue Tumbler",
                "category": "Other",
                "location_found": "Room 304",
                "date_found": "2026-12-05",
                "reported_by": "Guard Reyes",
            }),
            content_type="application/json",
        )
        self.assertEqual(post_response.status_code, 201)
        self.assertEqual(FoundItem.objects.count(), 2)

        # Authenticated POST /api/items/<pk>/claim/
        claim_response = self.client.post(
            api_claim_url,
            data=json.dumps({"claimed_by": "Ana Lopez"}),
            content_type="application/json",
        )
        self.assertEqual(claim_response.status_code, 200)
        claim_data = claim_response.json()
        self.assertEqual(claim_data["item"]["status"], "Claimed")
        self.assertEqual(claim_data["claimed_count"], 1)
        self.assertEqual(claim_data["unclaimed_count"], 1)

        # Method not allowed & missing item
        self.assertEqual(self.client.delete(api_list_url).status_code, 405)
        self.assertEqual(self.client.get(api_claim_url).status_code, 405)
        self.assertEqual(
            self.client.post(reverse("api_item_claim", args=[9999])).status_code,
            404,
        )
