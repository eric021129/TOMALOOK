"""Chapter 5 | 미분류 행사와 초기 제품 분류를 등록한다."""
from django.db import migrations
from django.db.models import Q


PRODUCT_CATEGORIES = (
    ("파운데이션", "Foundation"),
    ("아이섀도우", "Eyeshadow"),
    ("블러셔", "Blush"),
    ("하이라이터", "Highlighter"),
    ("립스틱", "Lipstick"),
    ("립틴트", "Lip Tint"),
    ("립글로스", "Lip Gloss"),
    ("립펜슬", "Lip Pencil"),
    ("립밤", "Lip Balm"),
    ("립오일", "Lip Oil"),
    ("컬러렌즈", "Colored Contact Lenses"),
    ("네일 폴리시", "Nail Polish"),
)


def seed_data(apps, schema_editor):
    db = schema_editor.connection.alias
    event_categories = apps.get_model("catalog", "EventCategory").objects.using(db)
    events = apps.get_model("catalog", "Event").objects.using(db)
    categories = apps.get_model("catalog", "Category").objects.using(db)

    # ID 확인과 초기 데이터 등록 사이에 다른 쓰기가 끼어들지 않게 한다.
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("LOCK TABLE event_category, event, category IN SHARE ROW EXCLUSIVE MODE")

    label = "Uncategorized"
    if event_categories.filter(
        Q(pk=1) | Q(name="미분류") | Q(name_en__iexact=label)
    ).exclude(pk=1, name="미분류", name_en=label).exists():
        raise RuntimeError("event_category의 ID 1 또는 미분류 이름이 기존 데이터와 충돌합니다.")
    if events.filter(Q(pk=1) | Q(name__iexact=label)).exclude(
        pk=1, category_id=1, name=label
    ).exists():
        raise RuntimeError("event의 ID 1 또는 Uncategorized 이름이 기존 데이터와 충돌합니다.")

    event_categories.get_or_create(pk=1, defaults={"name": "미분류", "name_en": label})
    events.get_or_create(pk=1, defaults={"name": label, "category_id": 1})

    # 명시적인 ID 입력은 PostgreSQL의 자동 번호를 증가시키지 않는다.
    # Chapter 3에서 생성한 IDENTITY 컬럼의 다음 번호가 기존 ID와 겹칠 때만 조정한다.
    with schema_editor.connection.cursor() as cursor:
        for table in ("event_category", "event", "category"):
            cursor.execute(
                "SELECT n.nspname, c.relname FROM pg_class c "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE c.oid = pg_get_serial_sequence(%s, 'id')::regclass",
                [table],
            )
            schema, sequence = cursor.fetchone()
            quote = schema_editor.quote_name
            cursor.execute(f"SELECT last_value, is_called FROM {quote(schema)}.{quote(sequence)}")
            last, called = cursor.fetchone()
            cursor.execute(f"SELECT MAX(id) FROM {quote(table)}")
            maximum = cursor.fetchone()[0]
            if maximum is not None and last + int(called) <= maximum:
                cursor.execute(
                    f"ALTER SEQUENCE {quote(schema)}.{quote(sequence)} RESTART WITH {maximum + 1}"
                )

    # 한글 이름이 같은 제품 분류는 그대로 유지한다.
    for name, name_en in PRODUCT_CATEGORIES:
        categories.get_or_create(name=name, defaults={"name_en": name_en})


class Migration(migrations.Migration):
    atomic = True
    dependencies = [("catalog", "0002_postgres_constraints")]
    # Rollback할 때 사용자가 참조 중이거나 원래 존재하던 데이터도 보존한다.
    operations = [migrations.RunPython(seed_data, reverse_code=migrations.RunPython.noop)]
