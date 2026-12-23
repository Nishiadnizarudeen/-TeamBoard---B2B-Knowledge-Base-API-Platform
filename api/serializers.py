from rest_framework import serializers


class RegisterRequestSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    company_name = serializers.CharField()
    email = serializers.EmailField(required=False, allow_blank=True)


class RegisterResponseSerializer(serializers.Serializer):
    username = serializers.CharField()
    company_name = serializers.CharField()
    api_key = serializers.CharField()
    access = serializers.CharField()


class LoginRequestSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class LoginResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    company_name = serializers.CharField()
    api_key = serializers.CharField()


class KBQueryRequestSerializer(serializers.Serializer):
    search = serializers.CharField()


class KBEntrySerializer(serializers.Serializer):
    id = serializers.CharField()
    question = serializers.CharField()
    answer = serializers.CharField()
    category = serializers.CharField()


class KBQueryResponseSerializer(serializers.Serializer):
    search = serializers.CharField()
    count = serializers.IntegerField()
    results = KBEntrySerializer(many=True)


class SearchTermCountSerializer(serializers.Serializer):
    search_term = serializers.CharField()
    count = serializers.IntegerField()


class AdminUsageSummarySerializer(serializers.Serializer):
    total_queries = serializers.IntegerField()
    active_companies = serializers.IntegerField()
    top_search_terms = SearchTermCountSerializer(many=True)
