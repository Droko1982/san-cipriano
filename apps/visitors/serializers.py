"""
Visitors serializers for API
"""

from rest_framework import serializers

from apps.content.packages import package_for

from .models import VisitorInquiry, VisitorCounter, ServiceChoice
from .questions import is_concrete_question


class VisitorInquirySerializer(serializers.ModelSerializer):
    """
    Serializer for visitor inquiry form submissions.
    """

    services = serializers.MultipleChoiceField(
        choices=ServiceChoice.choices,
        required=True
    )

    class Meta:
        model = VisitorInquiry
        fields = [
            "id",
            "full_name",
            "phone",
            "email",
            "city",
            "country",
            "estimated_arrival",
            "estimated_departure",
            "number_of_people",
            "number_of_children",
            "services",
            "special_requests",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        # Same mandatory details as VisitorInquiryForm
        extra_kwargs = {
            "estimated_arrival": {"required": True, "allow_null": False},
            "estimated_departure": {"required": True, "allow_null": False},
            "number_of_people": {"required": True, "min_value": 1, "max_value": 100},
            "special_requests": {"required": True, "allow_blank": False},
        }

    def validate_special_requests(self, value):
        if not is_concrete_question(value):
            raise serializers.ValidationError("Escribe una pregunta concreta.")
        return value

    def validate(self, attrs):
        if attrs["estimated_departure"] < attrs["estimated_arrival"]:
            raise serializers.ValidationError("La fecha de salida debe ser posterior a la de llegada.")
        # Same as the form: only the published packages, or people who already booked ("otro").
        nights = (attrs["estimated_departure"] - attrs["estimated_arrival"]).days
        if not package_for(attrs["services"], nights) and "otro" not in attrs["services"]:
            raise serializers.ValidationError("Elige un paquete.")
        return attrs

    def validate_services(self, value):
        """Convert to list for JSON storage."""
        return list(value)


class VisitorCounterSerializer(serializers.ModelSerializer):
    """
    Serializer for visitor counter.
    """

    total_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = VisitorCounter
        fields = ["total_count", "last_updated"]
