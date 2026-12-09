from django.db import migrations


def seed_categories(apps, schema_editor):
    Category = apps.get_model("registration", "Category")
    defaults = [
        ("Electronics", "Phones, laptops, chargers, earphones, and USB drives"),
        ("IDs & Documents", "Student IDs, driver licenses, notebooks, and folders"),
        ("Bags & Wallets", "Backpacks, purses, wallets, and pencil cases"),
        ("Keys", "Room keys, locker keys, and keychains"),
        ("Clothing & Accessories", "Jackets, umbrellas, eyeglasses, and watches"),
        ("Other", "Miscellaneous found items"),
    ]
    for name, description in defaults:
        Category.objects.get_or_create(
            name=name,
            defaults={"description": description},
        )


def unseed_categories(apps, schema_editor):
    Category = apps.get_model("registration", "Category")
    Category.objects.filter(
        name__in=[
            "Electronics",
            "IDs & Documents",
            "Bags & Wallets",
            "Keys",
            "Clothing & Accessories",
            "Other",
        ]
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("registration", "0002_category_founditem_delete_student"),
    ]

    operations = [
        migrations.RunPython(seed_categories, unseed_categories),
    ]
