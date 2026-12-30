from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models import Q

UNCATEGORIZED = 1

MEDIA_EXTENSIONS = {
    "photo": ("jpg", "jpeg", "png", "webp", "avif"),
    "gif": ("gif",),
    "video": ("mp4", "mov", "webm", "m4v"),
}


class EventCategory(models.Model):
    name = models.CharField("이름", unique=True)
    name_en = models.CharField("name", unique=True)

    class Meta:
        db_table = "event_category"
        verbose_name = "Event Category"
        verbose_name_plural = "Event Categories"

    def __str__(self):
        return self.name


class Event(models.Model):
    category = models.ForeignKey(
        EventCategory,
        on_delete=models.SET_DEFAULT,
        default=1,
    )
    name = models.CharField()

    class Meta:
        db_table = "event"

    def __str__(self):
        return f"{self.category.name} / {self.name}"


# 2. 셀럽과 소속 그룹, 아티스트
class CelebrityGroup(models.Model):
    name = models.CharField()
    name_en = models.CharField(null=True, blank=True)
    profile_image = models.ImageField(
        upload_to="celebrity_groups/",
        max_length=2048,
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "celebrity_group"

    def __str__(self):
        return f"{self.name} ({self.name_en})"


class Celebrity(models.Model):
    name = models.CharField()
    name_en = models.CharField(null=True, blank=True)
    profile_image = models.ImageField(
        upload_to="celebrities/",
        max_length=2048,
        null=True,
        blank=True,
    )
    group = models.ForeignKey(
        CelebrityGroup,
        on_delete=models.SET_DEFAULT,
        default=1,
        related_name="celebrities",
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "celebrity"
        verbose_name_plural = "celebrities"

    def __str__(self):
        return f"{self.name} ({self.group})" if self.group_id is not None else self.name


class MakeupArtist(models.Model):
    name = models.CharField(blank=True, null=True)
    instagram = models.CharField(blank=True, null=True)

    class Meta:
        db_table = "makeup_artist"
        constraints = [
            models.CheckConstraint(
                condition=(Q(name__isnull=False) & Q(name__regex=r"\S"))
                | (Q(instagram__isnull=False) & Q(instagram__regex=r"\S")),
                name="artist_has_identity",
            )
        ]

    def __str__(self):
        return f"{self.name({self.instagram})}"


# 3. 룩과 사진
class Look(models.Model):
    celebrity = models.ForeignKey(
        Celebrity,
        on_delete=models.RESTRICT,
        related_name="looks",
        verbose_name="셀럽",
    )
    event = models.ForeignKey(
        Event,
        on_delete=models.SET_DEFAULT,
        default=UNCATEGORIZED,
        db_default=UNCATEGORIZED,
        verbose_name="행사",
        related_name="looks",
    )
    taken_on = models.DateField("촬영일", blank=True, null=True, db_index=True)
    title = models.CharField("룩 제목", blank=True, null=True)
    description = models.TextField("설명", blank=True, null=True)
    source_url = models.URLField("원본 게시물 URL", max_length=2048)
    # through로 직접 만든 중간 모델을 지정한다. look 테이블에 두 컬럼이 생기지 않는다.
    makeup_artists = models.ManyToManyField(
        MakeupArtist, through="LookMakeupArtist", related_name="looks", blank=True
    )
    products = models.ManyToManyField(
        "Product", through="ProductUsage", related_name="looks", blank=True
    )

    class Meta:
        db_table = "look"
        verbose_name = verbose_name_plural = "룩"
        constraints = [
            models.CheckConstraint(
                condition=Q(source_url__regex=r"\S"), name="look_has_source"
            )
        ]

    def __str__(self):
        return f"{self.celebrity} / {self.title or self.taken_on or self.pk}"


class Photo(models.Model):
    class MediaType(models.TextChoices):
        PHOTO = "photo", "사진"
        GIF = "gif", "GIF"
        VIDEO = "video", "영상"

    look = models.ForeignKey(
        Look,
        on_delete=models.CASCADE,
        related_name="photos",
        db_index=False,
    )
    image = models.FileField(
        "사진, GIF 또는 영상",
        upload_to="looks/",
        max_length=2048,
        validators=[
            FileExtensionValidator(
                allowed_extensions=[
                    ext for group in MEDIA_EXTENSIONS.values() for ext in group
                ]
            )
        ],
    )
    media_type = models.CharField(
        "종류", choices=MediaType, default="photo", db_default="photo"
    )
    source_url = models.URLField(
        "개별 미디어 출처", max_length=2048, blank=True, null=True
    )
    sort_order = models.PositiveIntegerField("순서", default=0, db_default=0)

    class Meta:
        db_table = "photo"
        verbose_name = verbose_name_plural = "사진 및 영상"
        ordering = ["sort_order", "pk"]
        indexes = [models.Index(fields=["look", "sort_order"], name="photo_look_order")]
        constraints = [
            models.CheckConstraint(
                condition=Q(media_type__in=["photo", "gif", "video"]),
                name="photo_media_type_valid",
            ),
        ]

    def clean(self):
        super().clean()
        if self.image and self.media_type in MEDIA_EXTENSIONS:
            allowed = MEDIA_EXTENSIONS[self.media_type]
            if Path(self.image.name).suffix.lower().lstrip(".") not in allowed:
                raise ValidationError(
                    f"파일과 미디어 종류를 확인해 주세요. 선택한 종류의 확장자는 {', '.join(allowed)}입니다."
                )

    def __str__(self):
        return f"{self.get_media_type_display()} ({self.sort_order})"


# 4. 제품과 색상 옵션
# 호수는 앞자리 0과 영문자를 유지할 수 있도록 문자열로 저장한다.
class Brand(models.Model):
    name = models.CharField("이름")
    name_en = models.CharField("영문명", null=True, blank=True)
    profile_image = models.ImageField(
        "대표 이미지",
        upload_to="brands/",
        max_length=2048,
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "brand"
        verbose_name = verbose_name_plural = "브랜드"

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField("분류명", unique=True)
    name_en = models.CharField("영문명", null=True, blank=True)

    class Meta:
        db_table = "category"
        verbose_name = verbose_name_plural = "제품 분류"

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField("이름")
    name_en = models.CharField("영문명", null=True, blank=True)
    profile_image = models.ImageField(
        "대표 이미지",
        upload_to="products/",
        max_length=2048,
        null=True,
        blank=True,
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.RESTRICT,
        related_name="products",
        verbose_name="브랜드",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.RESTRICT,
        related_name="products",
        verbose_name="제품 분류",
    )

    class Meta:
        db_table = "product"
        verbose_name = verbose_name_plural = "제품"

    def __str__(self):
        return f"{self.brand} / {self.name}"


class ProductShade(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.RESTRICT,
        related_name="shades",
        db_index=False,
        verbose_name="제품",
    )
    shade_number = models.CharField("호수", null=True, blank=True)
    shade_name = models.CharField("색상명", null=True, blank=True)
    shade_name_en = models.CharField("영문 색상명", null=True, blank=True)
    profile_image = models.ImageField(
        "색상별 이미지",
        upload_to="product_shades/",
        max_length=2048,
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "product_shade"
        verbose_name = verbose_name_plural = "제품 색상"
        constraints = [
            models.CheckConstraint(
                condition=(Q(shade_number__isnull=False) & Q(shade_number__regex=r"\S"))
                | (Q(shade_name__isnull=False) & Q(shade_name__regex=r"\S"))
                | (Q(shade_name_en__isnull=False) & Q(shade_name_en__regex=r"\S")),
                name="shade_has_identity",
            ),
            models.UniqueConstraint(
                fields=["product", "id"], name="unique_product_shade_id"
            ),
            models.UniqueConstraint(
                fields=["product", "shade_number"], name="shade_per_product"
            ),
        ]

    def clean(self):
        if not any(
            (v or "").strip()
            for v in (self.shade_number, self.shade_name, self.shade_name_en)
        ):
            raise ValidationError("호수나 색상명을 입력해 주세요.")

    def __str__(self):
        label = " ".join(
            v for v in (self.shade_number, self.shade_name, self.shade_name_en) if v
        )
        return f"{self.product} / {label}"


# 5. 두 가지 중간 모델
# Admin에서 각 연결을 id로 관리하고, 같은 룩에 같은 아티스트를 중복 등록하지 못하게 한다.
class LookMakeupArtist(models.Model):
    look = models.ForeignKey(
        Look,
        on_delete=models.CASCADE,
        db_index=False,
    )
    makeup_artist = models.ForeignKey(
        MakeupArtist,
        on_delete=models.CASCADE,
    )

    class Meta:
        db_table = "look_makeup_artist"
        constraints = (
            models.UniqueConstraint(
                fields=["look", "makeup_artist"],
                name="unique_look_makeup_artist",
            ),
        )


# 같은 제품을 볼과 입술에 사용했다면 두 행으로 기록한다. 별도 id가 필요하다.
# clean()은 full_clean() 또는 ModelForm 검증 시 수행된다. save()만으로는 실행되지 않는다.
# (product_id, shade_id)의 일치 조건은 0002에서 PostgreSQL 복합 FK로도 검사한다.
class ProductUsage(models.Model):
    look = models.ForeignKey(
        Look,
        on_delete=models.CASCADE,
        related_name="usages",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.RESTRICT,
        related_name="usages",
        db_index=False,
        verbose_name="제품",
    )
    shade = models.ForeignKey(
        ProductShade,
        on_delete=models.RESTRICT,
        null=True,
        blank=True,
        db_index=False,
        verbose_name="제품 색상",
    )
    application_area = models.CharField("사용 부위", null=True, blank=True)
    application_detail = models.TextField("세부 위치 및 사용법", null=True, blank=True)

    class Meta:
        db_table = "product_usage"
        verbose_name = verbose_name_plural = "제품 사용 기록"
        indexes = [
            models.Index(fields=["product", "shade"], name="usage_product_shade")
        ]

    def clean(self):
        if (
            self.product_id
            and self.shade_id
            and not ProductShade.objects.filter(
                pk=self.shade_id, product_id=self.product_id
            ).exists()
        ):
            raise ValidationError({"shade": "선택한 제품의 색상을 골라 주세요."})

    @property
    def display_image(self):
        if self.shade_id and self.shade.profile_image:
            return self.shade.profile_image
        return self.product.profile_image or None

    def __str__(self):
        return str(self.shade or self.product)
