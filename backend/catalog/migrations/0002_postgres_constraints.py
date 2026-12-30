"""Chapter 4 | Django 5.2 + PostgreSQL, catalog.0001_initial 이후 적용.

기본 FK가 이미 있는 Chapter 2 학습용 프로젝트 전용이다.
SQL로 직접 삭제할 때에도 ERD의 ON DELETE 규칙을 적용한다.
기본 행사와 행사 분류(id=1)는 다음 장의 Data Migration에서 준비한다.
"""

from django.db import migrations


# 자식 테이블, FK 컬럼, 부모 테이블, 부모 행 삭제 시 동작
# 각 항목은 기존 단일 FK 한 개를 교체한다. 이름은 PostgreSQL에서 조회한다.
RULES = (
    ("event", "category_id", "event_category", "RESTRICT"),
    ("look", "event_id", "event", "SET DEFAULT"),
    ("look", "celebrity_id", "celebrity", "RESTRICT"),
    ("photo", "look_id", "look", "CASCADE"),
    ("celebrity", "group_id", "celebrity_group", "SET NULL"),
    ("look_makeup_artist", "look_id", "look", "CASCADE"),
    ("look_makeup_artist", "makeup_artist_id", "makeup_artist", "CASCADE"),
    ("product", "brand_id", "brand", "RESTRICT"),
    ("product", "category_id", "category", "RESTRICT"),
    ("product_shade", "product_id", "product", "RESTRICT"),
    ("product_usage", "look_id", "look", "CASCADE"),
    ("product_usage", "product_id", "product", "RESTRICT"),
)


def replace_fk(
    child,
    parent,
    old_columns,
    old_target,
    new_columns,
    new_target,
    old_action,
    new_action,
):
    """고정된 스키마 상수만 사용한다. 조회한 이름은 format의 %I로 인용한다."""
    return f"""
    DO $chapter4$
    DECLARE
        fk_name text;
    BEGIN
        -- FK가 없거나 둘 이상이면 INTO STRICT가 예외를 내고 Migration 전체가 취소된다.
        SELECT c.conname INTO STRICT fk_name
        FROM pg_constraint AS c
        WHERE c.contype = 'f'
          AND c.conrelid = '{child}'::regclass
          AND c.confrelid = '{parent}'::regclass
          AND c.confdeltype = '{old_action}'
          AND c.confupdtype = 'a'
          AND c.confmatchtype = 's'
          AND c.convalidated
          AND c.condeferrable AND c.condeferred
          AND c.conkey = ARRAY(
              SELECT a.attnum
              FROM unnest(string_to_array('{old_columns}', ', ')) WITH ORDINALITY AS col(n, i)
              JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attname = col.n
              ORDER BY col.i
          )
          AND c.confkey = ARRAY(
              SELECT a.attnum
              FROM unnest(string_to_array('{old_target}', ', ')) WITH ORDINALITY AS col(n, i)
              JOIN pg_attribute a ON a.attrelid = c.confrelid AND a.attname = col.n
              ORDER BY col.i
          );

        -- 데이터와 PK는 유지하고 FK 정의만 교체한다. Django가 정한 이름도 유지한다.
        EXECUTE format('ALTER TABLE "{child}" DROP CONSTRAINT %I', fk_name);
        EXECUTE format(
            'ALTER TABLE "{child}" ADD CONSTRAINT %I '
            'FOREIGN KEY ({new_columns}) REFERENCES "{parent}" ({new_target}) '
            'ON DELETE {new_action} DEFERRABLE INITIALLY DEFERRED', fk_name
        );
    END
    $chapter4$;
    """


def change_rule(child, column, parent, action, *, new_columns=None, new_target="id"):
    # pg_constraint.confdeltype의 코드. a는 Django가 기본으로 만드는 NO ACTION이다.
    codes = {"RESTRICT": "r", "CASCADE": "c", "SET NULL": "n", "SET DEFAULT": "d"}
    new_columns = new_columns or column
    return migrations.RunSQL(
        sql=replace_fk(
            child, parent, column, "id", new_columns, new_target, "a", action
        ),
        reverse_sql=replace_fk(
            child,
            parent,
            new_columns,
            new_target,
            column,
            "id",
            codes[action],
            "NO ACTION",
        ),
    )


class Migration(migrations.Migration):
    atomic = True
    dependencies = [("catalog", "0001_initial")]

    operations = [
        # 잘못 연결된 기존 데이터를 자동 수정하지 않는다.
        migrations.RunSQL(
            sql="""
            DO $preflight$
            BEGIN
                IF EXISTS (
                    SELECT 1 FROM product_usage u
                    WHERE u.shade_id IS NOT NULL AND NOT EXISTS (
                        SELECT 1 FROM product_shade s
                        WHERE s.product_id = u.product_id AND s.id = u.shade_id
                    )
                ) THEN
                    RAISE EXCEPTION 'Check product_usage: shade_id does not match product_id';
                END IF;
                IF NOT EXISTS (
                    SELECT 1 FROM pg_attrdef d
                    JOIN pg_attribute a ON a.attrelid = d.adrelid AND a.attnum = d.adnum
                    WHERE d.adrelid = 'look'::regclass AND a.attname = 'event_id'
                      AND a.attnotnull AND pg_get_expr(d.adbin, d.adrelid) IN ('1', '1::bigint')
                ) THEN
                    RAISE EXCEPTION 'Expected look.event_id NOT NULL with db_default=1';
                END IF;
                IF EXISTS (SELECT 1 FROM event WHERE id = 1 AND
                           (name <> 'Uncategorized' OR category_id <> 1)) THEN
                    RAISE EXCEPTION 'Event ID 1 already belongs to another event';
                END IF;
            END
            $preflight$;
            """,
            reverse_sql=migrations.RunSQL.noop,
        ),
        *(change_rule(*rule) for rule in RULES),
        # shade_id가 NULL이면 MATCH SIMPLE에 따라 복합 FK를 건너뛴다.
        # 위의 product_usage.product_id 단독 FK는 이 경우에도 계속 검사한다.
        change_rule(
            "product_usage",
            "shade_id",
            "product_shade",
            "RESTRICT",
            new_columns="product_id, shade_id",
            new_target="product_id, id",
        ),
    ]
