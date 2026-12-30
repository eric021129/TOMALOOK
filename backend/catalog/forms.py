from django import forms
from django.urls import reverse

from .models import ProductShade, ProductUsage


def shades_for_product(product_id):
    """드롭다운과 저장 시 검증에 같은 색상 목록을 사용한다."""
    value = str(product_id)
    if len(value) > 19 or not value.isascii() or not value.isdigit():
        return ProductShade.objects.none()
    return (
        ProductShade.objects.filter(product_id=product_id)
        .select_related("product__brand")
        .order_by("shade_number", "pk")
    )


class ProductUsageForm(forms.ModelForm):
    shade = forms.ModelChoiceField(
        label="제품 색상",
        queryset=ProductShade.objects.none(),
        required=False,
        error_messages={"invalid_choice": "선택한 제품의 색상을 골라 주세요."},
    )

    class Meta:
        model = ProductUsage
        fields = ("product", "shade", "application_area", "application_detail")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "product" not in self.fields:
            return

        # 각 Inline의 prefix를 반영하고, 수정 중에는 제출한 제품을 우선한다.
        product_id = self["product"].value()
        shade = self.fields["shade"]
        shade.queryset = shades_for_product(product_id)
        shade.empty_label = (
            "색상 선택 안 함" if product_id else "제품을 먼저 선택하세요"
        )
        shade.widget.attrs["data-product-id"] = product_id or ""
        shade.widget.attrs["data-shades-url"] = reverse(
            "admin:catalog_look_product_shades"
        )
