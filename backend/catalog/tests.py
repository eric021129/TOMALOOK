from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import (
    Brand,
    Category,
    Celebrity,
    Event,
    EventCategory,
    Look,
    MakeupArtist,
    Product,
    ProductShade,
)


def image_upload(name):
    buffer = BytesIO()
    Image.new("RGB", (2, 2)).save(buffer, "PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
)
class CatalogAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_superuser(username="editor")
        cls.celebrity = Celebrity.objects.create(name="셀럽")
        cls.artist = MakeupArtist.objects.create(name="아티스트")
        cls.brand = Brand.objects.create(name="브랜드")
        cls.category = Category.objects.get(name_en="Blush")
        cls.product = Product.objects.create(
            name="블러셔",
            brand=cls.brand,
            category=cls.category,
            profile_image="base.png",
        )
        cls.shade = ProductShade.objects.create(
            product=cls.product, shade_number="01", profile_image="shade.png"
        )
        cls.other = Product.objects.create(
            name="다른 제품", brand=cls.brand, category=cls.category
        )

    def setUp(self):
        self.client.force_login(self.user)

    def look_data(self):
        return {
            "celebrity": self.celebrity.pk,
            "event": 1,
            "source_url": "https://example.org/look",
            "photos-TOTAL_FORMS": 0,
            "photos-INITIAL_FORMS": 0,
            "usages-TOTAL_FORMS": 1,
            "usages-INITIAL_FORMS": 0,
            "usages-0-product": self.product.pk,
            "usages-0-shade": self.shade.pk,
            "usages-0-application_area": "Cheek",
            "lookmakeupartist_set-TOTAL_FORMS": 1,
            "lookmakeupartist_set-INITIAL_FORMS": 0,
            "lookmakeupartist_set-0-makeup_artist": self.artist.pk,
        }

    def test_product_with_multiple_shades(self):
        response = self.client.post(
            reverse("admin:catalog_product_add"),
            {
                "name": "새 제품",
                "brand": self.brand.pk,
                "category": self.category.pk,
                "profile_image": image_upload("product.png"),
                "shades-TOTAL_FORMS": 2,
                "shades-INITIAL_FORMS": 0,
                "shades-0-shade_number": "01",
                "shades-0-profile_image": image_upload("pink.png"),
                "shades-1-shade_name": "코랄",
            },
        )
        self.assertEqual(response.status_code, 302)
        product = Product.objects.get(name="새 제품")
        self.assertEqual(product.shades.count(), 2)
        page = self.client.get(
            reverse("admin:catalog_product_change", args=[product.pk])
        )
        self.assertContains(page, 'src="/media/products/product.png"')
        self.assertContains(page, 'src="/media/product_shades/pink.png"')

    def test_product_without_shades_allows_empty_inline(self):
        response = self.client.post(
            reverse("admin:catalog_product_add"),
            {
                "name": "단일 제품",
                "brand": self.brand.pk,
                "category": self.category.pk,
                "shades-TOTAL_FORMS": 1,
                "shades-INITIAL_FORMS": 0,
                "shades-0-shade_number": "",
                "shades-0-shade_name": "",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Product.objects.get(name="단일 제품").shades.exists())

    def test_look_inlines_create_edit_and_delete(self):
        data = self.look_data()
        data.update(
            {
                "photos-TOTAL_FORMS": 2,
                "photos-0-image": image_upload("face.png"),
                "photos-0-media_type": "photo",
                "photos-0-sort_order": 0,
                "photos-1-image": SimpleUploadedFile("clip.mp4", b"test", "video/mp4"),
                "photos-1-media_type": "video",
                "photos-1-sort_order": 1,
                "usages-TOTAL_FORMS": 2,
                "usages-1-product": self.product.pk,
                "usages-1-application_area": "Lip",
            }
        )
        response = self.client.post(reverse("admin:catalog_look_add"), data)
        self.assertEqual(response.status_code, 302)
        look = Look.objects.get()
        self.assertEqual(look.photos.count(), 2)
        self.assertEqual(look.usages.count(), 2)
        self.assertEqual(look.makeup_artists.get(), self.artist)
        url = reverse("admin:catalog_look_change", args=[look.pk])
        page = self.client.get(url)
        self.assertContains(page, 'src="/media/looks/face.png"')
        self.assertContains(page, '<video src="/media/looks/clip.mp4"')
        self.assertContains(page, 'src="/media/shade.png"')
        self.assertContains(page, 'src="/media/base.png"')
        self.assertContains(page, "data-shades-url=", count=4)
        self.assertContains(page, f'data-product-id="{self.product.pk}"', count=2)
        self.assertContains(page, f'<option value="{self.shade.pk}" selected>')

        data = self.look_data()
        first, second = look.usages.order_by("pk")
        data.update(
            {
                "usages-TOTAL_FORMS": 2,
                "usages-INITIAL_FORMS": 2,
                "usages-0-id": first.pk,
                "usages-0-product": self.other.pk,
                "usages-0-shade": "",
                "usages-1-id": second.pk,
                "usages-1-DELETE": "on",
                "lookmakeupartist_set-INITIAL_FORMS": 1,
                "lookmakeupartist_set-0-id": look.lookmakeupartist_set.get().pk,
            }
        )
        self.assertEqual(self.client.post(url, data).status_code, 302)
        self.assertEqual(look.usages.get().product, self.other)
        self.assertIsNone(look.usages.get().shade)
        delete_url = reverse("admin:catalog_look_delete", args=[look.pk])
        self.assertEqual(self.client.post(delete_url, {"post": "yes"}).status_code, 302)
        self.assertFalse(Look.objects.exists())
        self.assertTrue(MakeupArtist.objects.filter(pk=self.artist.pk).exists())

    def test_shade_dropdown_and_permissions(self):
        url = reverse("admin:catalog_look_product_shades")
        page = self.client.get(reverse("admin:catalog_look_add"))
        self.assertContains(page, "catalog/js/product_shade.js")
        self.assertContains(page, "data-shades-url=", count=2)
        result = self.client.get(url, {"product": self.product.pk}).json()
        self.assertEqual(
            result["shades"], [{"id": str(self.shade.pk), "label": str(self.shade)}]
        )
        for value in (self.other.pk, "", "invalid"):
            self.assertEqual(
                self.client.get(url, {"product": value}).json()["shades"], []
            )
        staff = get_user_model().objects.create_user(username="staff", is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(
            self.client.get(url, {"product": self.product.pk}).status_code, 403
        )
        self.client.logout()
        self.assertEqual(self.client.get(url).status_code, 302)

    def test_reject_shade_from_another_product(self):
        data = self.look_data()
        data["usages-0-product"] = self.other.pk
        page = self.client.post(reverse("admin:catalog_look_add"), data)
        self.assertContains(page, "선택한 제품의 색상을 골라 주세요.")
        self.assertFalse(Look.objects.exists())

    def test_reject_media_type_mismatch(self):
        data = self.look_data()
        data.update(
            {
                "photos-TOTAL_FORMS": 1,
                "photos-0-image": image_upload("face.png"),
                "photos-0-media_type": "video",
                "photos-0-sort_order": 0,
            }
        )
        page = self.client.post(reverse("admin:catalog_look_add"), data)
        self.assertContains(page, "파일과 미디어 종류를 확인해 주세요.")
        self.assertFalse(Look.objects.exists())

    def test_reject_duplicate_artist(self):
        data = self.look_data()
        data["lookmakeupartist_set-TOTAL_FORMS"] = 2
        data["lookmakeupartist_set-1-makeup_artist"] = self.artist.pk
        page = self.client.post(reverse("admin:catalog_look_add"), data)
        self.assertEqual(page.status_code, 200)
        self.assertTrue(page.context["errors"])
        self.assertFalse(Look.objects.exists())

    def test_reserved_event_and_category_are_read_only(self):
        for model in (Event, EventCategory):
            prefix = f"admin:catalog_{model._meta.model_name}_"
            obj = model.objects.get(pk=1)
            change = reverse(prefix + "change", args=[1])
            self.assertEqual(self.client.get(change).status_code, 200)
            self.assertEqual(
                self.client.post(change, {"name": "변경"}).status_code, 403
            )
            delete = reverse(prefix + "delete", args=[1])
            self.assertEqual(self.client.post(delete, {"post": "yes"}).status_code, 403)
            self.client.post(
                reverse(prefix + "changelist"),
                {"action": "delete_selected", "_selected_action": "1", "post": "yes"},
            )
            self.assertEqual(model.objects.get(pk=1).name, obj.name)
