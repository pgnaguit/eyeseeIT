from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render, redirect, get_object_or_404
from .models import FoundItem
from .forms import FoundItemForm


@login_required
def item_create(request):
    if request.method == "POST":
        form = FoundItemForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("item_list")
    else:
        form = FoundItemForm()
    return render(
        request,
        "registration/item_form.html",
        {"form": form},
    )


@login_required
def item_list(request):
    items = FoundItem.objects.select_related("category").all()
    return render(
        request,
        "registration/item_list.html",
        {"items": items},
    )


@login_required
def item_update(request, pk):
    item = get_object_or_404(FoundItem, pk=pk)
    if request.method == "POST":
        form = FoundItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect("item_list")
    else:
        form = FoundItemForm(instance=item)
    return render(
        request,
        "registration/item_form.html",
        {"form": form, "item": item},
    )


@login_required
def item_delete(request, pk):
    item = get_object_or_404(FoundItem, pk=pk)
    if request.method == "POST":
        item.delete()
        return redirect("item_list")
    return render(
        request,
        "registration/item_confirm_delete.html",
        {"item": item},
    )


@login_required
def item_dashboard(request):
    items = FoundItem.objects.select_related("category").all()
    total_items = items.count()
    unclaimed_items = items.filter(status=FoundItem.STATUS_UNCLAIMED).count()
    claimed_items = items.filter(status=FoundItem.STATUS_CLAIMED).count()

    category_summary = (
        items
        .values("category__name")
        .annotate(total=Count("id"))
        .order_by("category__name")
    )

    return render(
        request,
        "registration/item_dashboard.html",
        {
            "total_items": total_items,
            "unclaimed_items": unclaimed_items,
            "claimed_items": claimed_items,
            "category_summary": category_summary,
        },
    )
