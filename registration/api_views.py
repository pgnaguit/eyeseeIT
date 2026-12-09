import json
from django.db.models import Q
from django.http import JsonResponse
from .forms import FoundItemForm
from .models import Category, FoundItem


def _serialize_item(item):
    return {
        "id": item.id,
        "item_name": item.item_name,
        "category_id": item.category_id,
        "category": item.category.name,
        "description": item.description,
        "location_found": item.location_found,
        "date_found": item.date_found.isoformat(),
        "status": item.status,
        "reported_by": item.reported_by,
        "claimed_by": item.claimed_by,
    }


def _dashboard_counts():
    all_items = FoundItem.objects.all()
    return {
        "count": all_items.count(),
        "unclaimed_count": all_items.filter(status=FoundItem.STATUS_UNCLAIMED).count(),
        "claimed_count": all_items.filter(status=FoundItem.STATUS_CLAIMED).count(),
    }


def _parse_request_data(request):
    if request.content_type and "application/json" in request.content_type:
        if not request.body:
            return {}
        return json.loads(request.body.decode("utf-8"))
    return request.POST.dict()


def api_item_list(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Authentication required."},
            status=401,
        )

    if request.method == "GET":
        items = FoundItem.objects.select_related("category").all()

        search_query = request.GET.get("q", "").strip()
        category_filter = request.GET.get("category", "").strip()
        status_filter = request.GET.get("status", "").strip()

        if search_query:
            items = items.filter(
                Q(item_name__icontains=search_query)
                | Q(location_found__icontains=search_query)
                | Q(reported_by__icontains=search_query)
            )
        if category_filter:
            items = items.filter(category__name__iexact=category_filter)
        if status_filter:
            items = items.filter(status__iexact=status_filter)

        data = [_serialize_item(item) for item in items]
        counts = _dashboard_counts()

        return JsonResponse({
            "count": len(data),
            "total_count": counts["count"],
            "unclaimed_count": counts["unclaimed_count"],
            "claimed_count": counts["claimed_count"],
            "items": data,
        })

    if request.method == "POST":
        try:
            payload = _parse_request_data(request)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON payload."}, status=400)

        if "category" in payload and not str(payload["category"]).isdigit():
            category_obj = Category.objects.filter(
                name__iexact=str(payload["category"]).strip()
            ).first()
            if category_obj:
                payload["category"] = category_obj.id

        if not payload.get("status"):
            payload["status"] = FoundItem.STATUS_UNCLAIMED

        form = FoundItemForm(payload)
        if form.is_valid():
            item = form.save()
            counts = _dashboard_counts()
            return JsonResponse(
                {
                    "message": "Found item created successfully.",
                    "item": _serialize_item(item),
                    "total_count": counts["count"],
                    "unclaimed_count": counts["unclaimed_count"],
                    "claimed_count": counts["claimed_count"],
                },
                status=201,
            )

        return JsonResponse(
            {"error": "Validation failed.", "errors": form.errors},
            status=400,
        )

    return JsonResponse(
        {"error": "Method not allowed."},
        status=405,
    )


def api_item_claim(request, pk):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Authentication required."},
            status=401,
        )

    if request.method != "POST":
        return JsonResponse(
            {"error": "Method not allowed."},
            status=405,
        )

    try:
        item = FoundItem.objects.select_related("category").get(pk=pk)
    except FoundItem.DoesNotExist:
        return JsonResponse(
            {"error": "Found item not found."},
            status=404,
        )

    try:
        payload = _parse_request_data(request)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON payload."}, status=400)

    claimed_by = str(payload.get("claimed_by", "")).strip()
    if claimed_by:
        item.claimed_by = claimed_by

    item.status = FoundItem.STATUS_CLAIMED
    item.save()

    counts = _dashboard_counts()
    return JsonResponse(
        {
            "message": "Item marked as claimed.",
            "item": _serialize_item(item),
            "total_count": counts["count"],
            "unclaimed_count": counts["unclaimed_count"],
            "claimed_count": counts["claimed_count"],
        },
        status=200,
    )
