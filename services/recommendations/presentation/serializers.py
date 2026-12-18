"""Serializery DRF - kształt JSON-a na wejściu (request) i wyjściu (DTO)."""

from rest_framework import serializers


class CreatePoolRequestSerializer(serializers.Serializer):
    reader_id = serializers.UUIDField()


class PrepareRecommendationsRequestSerializer(serializers.Serializer):
    book_ids = serializers.ListField(child=serializers.UUIDField())


class BookRequestSerializer(serializers.Serializer):
    book_id = serializers.UUIDField()
    is_premium = serializers.BooleanField(default=False)


class RecommendationPoolSerializer(serializers.Serializer):
    pool_id = serializers.UUIDField()
    reader_id = serializers.UUIDField()
    waiting_book_ids = serializers.ListField(child=serializers.UUIDField())
    liked_book_ids = serializers.ListField(child=serializers.UUIDField())
    can_undo = serializers.BooleanField()
