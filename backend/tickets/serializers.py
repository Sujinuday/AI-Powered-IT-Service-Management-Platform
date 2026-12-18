
from rest_framework import serializers
from .models import Ticket, TicketComment, TicketHistory


class TicketSerializer(serializers.ModelSerializer):

    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True
    )

    assigned_to_username = serializers.CharField(
        source="assigned_to.username",
        read_only=True
    )

    class Meta:
        model = Ticket

        fields = [
            "id",
            "title",
            "description",
            "category",
            "priority",
            "status",
            "created_by",
            "created_by_username",
            "assigned_to",
            "assigned_to_username",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "status",
            "created_by",
            "created_by_username",
            "assigned_to",
            "assigned_to_username",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        validated_data["status"] = "OPEN"
        return super().create(validated_data)


class TicketCommentSerializer(serializers.ModelSerializer):

    author_username = serializers.CharField(
        source="author.username",
        read_only=True
    )

    class Meta:
        model = TicketComment

        fields = [
            "id",
            "ticket",
            "author",
            "author_username",
            "message",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "author",
            "author_username",
            "created_at",
        ]


class TicketHistorySerializer(serializers.ModelSerializer):

    performed_by_username = serializers.CharField(
        source="performed_by.username",
        read_only=True,
        allow_null=True
    )

    performed_by_role = serializers.CharField(
        source="performed_by.profile.role",
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = TicketHistory

        fields = [
            "id",
            "ticket",
            "performed_by",
            "performed_by_username",
            "performed_by_role",
            "action",
            "description",
            "old_value",
            "new_value",
            "created_at",
        ]

        read_only_fields = fields
