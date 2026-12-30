from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.urls import path
from django.utils.html import format_html

from .forms import ProductUsageForm, shades_for_product
from .models import (
    UNCATEGORIZED,
    Brand,
    Category,
    Celebrity,
    CelebrityGroup,
    Event,
    EventCategory,
    Look,
    LookMakeupArtist,
    MakeupArtist,
    Photo,
    Product,
    ProductShade,
    ProductUsage,
)


def thumbnail(image):
    if not image:
        return None
    return format_html(
        '<img src="{}" alt="이미지 미리보기" loading="lazy" '
        'style="max-width:120px;max-height:90px">',
        image.url,
    )


class ProfilePreviewMixin:
    readonly_fields = ("image_preview",)

    @admin.display(description="저장된 이미지")
    def image_preview(self, obj):
        return thumbnail(obj.profile_image)


class EventBaseAdmin(admin.ModelAdmin):
    """기본 미분류 항목은 Admin에서 조회만 허용한다."""

    def has_change_permission(self, request, obj=None):
        if obj is not None and obj.pk == UNCATEGORIZED:
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if obj is not None and obj.pk == UNCATEGORIZED:
            return False
        return super().has_delete_permission(request, obj)


# 행사 분류
@admin.register(EventCategory)
class EventCategoryAdmin(EventBaseAdmin):
    list_display = ("id", "name", "name_en")
    list_display_links = ("id", "name")
    search_fields = ("name", "name_en")
    ordering = ("name",)


# 행사
@admin.register(Event)
class EventAdmin(EventBaseAdmin):
    list_display = ("id", "name", "category")
    list_display_links = ("id", "name")
    search_fields = ("name", "category__name", "category__name_en")
    list_filter = ("category",)
    ordering = ("name",)


# 그룹
@admin.register(CelebrityGroup)
class CelebrityGroupAdmin(ProfilePreviewMixin, admin.ModelAdmin):
    list_display = ("id", "name", "name_en", "image_preview")
    list_display_links = ("id", "name")
    search_fields = ("name", "name_en")
    ordering = ("name",)


# 셀럽
@admin.register(Celebrity)
class CelebrityAdmin(ProfilePreviewMixin, admin.ModelAdmin):
    list_display = ("id", "name", "name_en", "group", "image_preview")
    list_select_related = ("group",)
    list_display_links = ("id", "name")
    search_fields = ("name", "name_en", "group__name", "group__name_en")
    list_filter = ("group",)
    ordering = ("name",)


# 메이크업 아티스트
@admin.register(MakeupArtist)
class MakeupArtistAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "instagram")
    list_display_links = ("id", "name", "instagram")
    search_fields = ("name", "instagram")
    ordering = ("name", "instagram")


# 브랜드
@admin.register(Brand)
class BrandAdmin(ProfilePreviewMixin, admin.ModelAdmin):
    list_display = ("id", "name", "name_en", "image_preview")
    list_display_links = ("id", "name")
    search_fields = ("name", "name_en")
    ordering = ("name",)


# 제품 분류
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "name_en")
    list_display_links = ("id", "name")
    search_fields = ("name", "name_en")
    ordering = ("id",)


# 제품 색상 Inline
class ProductShadeInline(ProfilePreviewMixin, admin.TabularInline):
    model = ProductShade
    fields = (
        "shade_number",
        "shade_name",
        "shade_name_en",
        "profile_image",
        "image_preview",
    )
    extra = 1


# 제품
@admin.register(Product)
class ProductAdmin(ProfilePreviewMixin, admin.ModelAdmin):
    list_display = ("id", "name", "name_en", "brand", "category", "image_preview")
    list_display_links = ("id", "name")
    search_fields = ("name", "name_en", "brand__name", "brand__name_en")
    list_filter = ("brand", "category")
    ordering = ("name",)
    inlines = (ProductShadeInline,)


class PhotoInline(admin.TabularInline):
    model = Photo
    fields = ("image", "media_type", "sort_order", "source_url", "media_preview")
    readonly_fields = ("media_preview",)
    extra = 1

    @admin.display(description="저장된 미디어")
    def media_preview(self, obj):
        if not obj.image:
            return None
        if obj.media_type == Photo.MediaType.VIDEO:
            return format_html(
                '<video src="{}" controls preload="metadata" width="180"></video>',
                obj.image.url,
            )
        return thumbnail(obj.image)


class ProductUsageInline(admin.StackedInline):
    model = ProductUsage
    form = ProductUsageForm
    fields = (
        "product",
        "shade",
        "image_preview",
        "application_area",
        "application_detail",
    )
    readonly_fields = ("image_preview",)
    autocomplete_fields = ("product",)
    extra = 1

    class Media:
        js = ("admin/js/jquery.init.js", "catalog/js/product_shade.js")

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("product__brand", "shade__product__brand")
        )

    @admin.display(description="저장된 제품 이미지")
    def image_preview(self, obj):
        if obj.product_id:
            return thumbnail(obj.display_image)
        return None


class LookMakeupArtistInline(admin.TabularInline):
    model = LookMakeupArtist
    verbose_name = verbose_name_plural = "담당 메이크업 아티스트"
    fields = ("makeup_artist",)
    extra = 1


# 룩
@admin.register(Look)
class LookAdmin(admin.ModelAdmin):
    list_display = ("id", "celebrity", "title", "event", "taken_on")
    list_display_links = ("id", "celebrity", "title")
    search_fields = ("title", "celebrity__name", "celebrity__name_en", "event__name")
    list_filter = ("event__category", "taken_on")
    ordering = ("-id",)
    list_select_related = ("celebrity__group", "event")
    inlines = (PhotoInline, ProductUsageInline, LookMakeupArtistInline)

    def get_urls(self):
        return [
            path(
                "product-shades/",
                self.admin_site.admin_view(self.product_shades),
                name="catalog_look_product_shades",
            ),
            *super().get_urls(),
        ]

    def product_shades(self, request):
        if not (
            (self.has_add_permission(request) or self.has_change_permission(request))
            and (
                request.user.has_perm("catalog.add_productusage")
                or request.user.has_perm("catalog.change_productusage")
            )
        ):
            raise PermissionDenied
        shades = shades_for_product(request.GET.get("product"))
        return JsonResponse(
            {"shades": [{"id": str(s.pk), "label": str(s)} for s in shades]}
        )
