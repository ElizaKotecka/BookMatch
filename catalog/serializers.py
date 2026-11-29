"""Serializery DRF: konwersja JSON <-> modele oraz walidacja danych wejściowych."""

from rest_framework import serializers

from .repositories import tag_repository


class AuditFieldsSerializer(serializers.Serializer):
    """Pola wspólne z BaseModel – tylko do odczytu."""

    id = serializers.IntegerField(read_only=True)
    deleted = serializers.BooleanField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    created_by = serializers.UUIDField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True, allow_null=True)
    updated_by = serializers.UUIDField(read_only=True, allow_null=True)


class TagSerializer(AuditFieldsSerializer):
    name = serializers.CharField(max_length=50)


class BookSerializer(AuditFieldsSerializer):
    title = serializers.CharField(max_length=300)
    author = serializers.CharField(max_length=200)
    isbn = serializers.CharField(max_length=17)
    publication_year = serializers.IntegerField(required=False, allow_null=True, min_value=0)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    cover_url = serializers.URLField(required=False, allow_null=True)

    # Odczyt: pełne obiekty tagów. Zapis: lista identyfikatorów tagów.
    tags = TagSerializer(many=True, read_only=True)
    tag_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        default=list,
    )

    def validate_tag_ids(self, tag_ids: list[int]):
        found, missing = [], []
        for tag_id in dict.fromkeys(tag_ids):  # usuwa duplikaty, zachowuje kolejność
            tag = tag_repository.get(tag_id)
            (found if tag else missing).append(tag or tag_id)
        if missing:
            raise serializers.ValidationError(f"Nie znaleziono tagów o id: {missing}")
        return found

    def to_internal_value(self, data):
        values = super().to_internal_value(data)
        values["tags"] = values.pop("tag_ids")
        return values
