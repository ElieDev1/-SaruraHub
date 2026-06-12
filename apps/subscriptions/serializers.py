from rest_framework import serializers

from .models import Plan, Subscription


class PlanSerializer(serializers.ModelSerializer):
    tier_display = serializers.CharField(source="get_tier_display", read_only=True)

    class Meta:
        model = Plan
        fields = [
            "id",
            "tier",
            "tier_display",
            "name",
            "price_monthly",
            "price_yearly",
            "currency",
            "description",
            "max_listings",
            "can_feature_listings",
            "can_access_premium_training",
            "has_priority_support",
            "has_weather_alerts_sms",
            "is_active",
        ]


class SubscriptionSerializer(serializers.ModelSerializer):
    plan_detail = PlanSerializer(source="plan", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    is_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Subscription
        fields = [
            "id",
            "user",
            "plan",
            "plan_detail",
            "status",
            "status_display",
            "started_at",
            "expires_at",
            "auto_renew",
            "is_active",
        ]
        read_only_fields = ["user", "started_at"]

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)
