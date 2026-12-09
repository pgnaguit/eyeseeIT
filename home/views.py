from django.shortcuts import redirect, render


def home_redirect(request):
    return redirect("item_list")


def dynamic_form(request):
    if request.method == "POST":
        item_name = request.POST.get("item_name")
        location_found = request.POST.get("location_found")
        reported_by = request.POST.get("reported_by")
        context = {
            "item_name": item_name,
            "location_found": location_found,
            "reported_by": reported_by,
        }
        return render(
            request,
            "home/welcome.html",
            context,
        )
    return render(
        request,
        "home/dynamic_form.html",
    )
