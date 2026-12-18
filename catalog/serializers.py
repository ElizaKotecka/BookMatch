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
    # source="tags" - po walidacji lista trafia do pola "tags" książki
    tag_ids = serializers.ListField(
        child=serializers.IntegerField(),
        source="tags",
        write_only=True,
        required=False,
        default=list,
    )

    def validate_tag_ids(self, tag_ids: list[int]):
        # zamieniamy id na obiekty Tag
        tags = []
        for tag_id in tag_ids:
            tag = tag_repository.get(tag_id)
            if tag is None:
                raise serializers.ValidationError(f"Nie znaleziono tagu o id {tag_id}.")
            tags.append(tag)
        return tags
