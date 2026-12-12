from rest_framework import serializers

from .models import Peribahasa, Suggestion, Theme


class ThemeSerializer(serializers.ModelSerializer):
    count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Theme
        fields = ["id", "name", "slug", "emoji", "description", "count"]


class ThemeMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Theme
        fields = ["id", "name", "slug", "emoji"]


class PeribahasaSerializer(serializers.ModelSerializer):
    themes = ThemeMiniSerializer(many=True, read_only=True)
    type_label = serializers.CharField(source="get_type_display", read_only=True)
    is_bookmarked = serializers.SerializerMethodField()

    class Meta:
        model = Peribahasa
        fields = [
            "id", "text", "type", "type_label", "meaning", "literal", "example",
            "difficulty", "emoji", "image_url", "themes", "is_bookmarked",
        ]

    def get_is_bookmarked(self, obj):
        ids = self.context.get("bookmark_ids")
        return bool(ids) and obj.id in ids


class AnswerSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    correct = serializers.BooleanField()
    mode = serializers.CharField(required=False, allow_blank=True)


class ReviewSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    known = serializers.BooleanField()


class SuggestionSerializer(serializers.ModelSerializer):
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Suggestion
        fields = ["id", "text", "meaning", "example", "status", "status_label", "admin_note", "created_at"]
        read_only_fields = ["status", "admin_note", "created_at"]

    def validate_text(self, value):
        value = " ".join(value.split())
        if len(value) < 5:
            raise serializers.ValidationError("Peribahasa terlalu pendek.")
        if Peribahasa.objects.filter(text__iexact=value).exists():
            raise serializers.ValidationError("Peribahasa ini sudah ada dalam koleksi.")
        return value

    def validate_meaning(self, value):
        value = value.strip()
        if len(value) < 10:
            raise serializers.ValidationError("Sila tulis maksud dengan lebih lengkap (sekurang-kurangnya 10 huruf).")
        return value

    def validate(self, attrs):
        user = self.context["request"].user
        pending = Suggestion.objects.filter(user=user, status=Suggestion.Status.PENDING).count()
        if pending >= 10:
            raise serializers.ValidationError("Anda ada 10 cadangan yang masih menunggu semakan.")
        return attrs
