from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Count, Q
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema

from .models import KBEntry, QueryLog
from .permissions import IsAdminUser
from .serializers import (
    AdminUsageSummarySerializer,
    KBQueryRequestSerializer,
    KBQueryResponseSerializer,
    LoginRequestSerializer,
    LoginResponseSerializer,
    RegisterRequestSerializer,
    RegisterResponseSerializer,
)


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        request=RegisterRequestSerializer,
        responses={201: RegisterResponseSerializer},
        description='Register a company and return its API key and JWT access token.',
    )
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        company_name = request.data.get('company_name')
        email = request.data.get('email', '')

        if not all([username, password, company_name]):
            return Response(
                {'error': 'username, password, and company_name are required'},
                status=400,
            )
        if User.objects.filter(username=username).exists():
            return Response({'error': 'Username already exists'}, status=400)

        user = User.objects.create_user(
            username=username,
            password=password,
            email=email,
        )
        company = user.company
        company.company_name = company_name
        company.save(update_fields=['company_name'])

        access = str(RefreshToken.for_user(user).access_token)
        return Response(
            {
                'username': user.username,
                'company_name': company.company_name,
                'api_key': company.api_key,
                'access': access,
            },
            status=201,
        )


class LoginView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        request=LoginRequestSerializer,
        responses={200: LoginResponseSerializer},
        description='Authenticate a company user and return a JWT access token.',
    )
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user is None:
            return Response(
                {'error': 'Invalid username or password'},
                status=401,
            )

        company = user.company
        access = str(RefreshToken.for_user(user).access_token)
        return Response(
            {
                'access': access,
                'company_name': company.company_name,
                'api_key': company.api_key,
            },
            status=200,
        )


class KBQueryView(APIView):
    @extend_schema(
        request=KBQueryRequestSerializer,
        responses={200: KBQueryResponseSerializer},
        description='Search knowledge-base questions and answers. Requires a JWT.',
    )
    def post(self, request):
        search_term = request.data.get('search')
        if search_term is None or not str(search_term).strip():
            return Response({'error': 'search is required'}, status=400)

        search_term = str(search_term).strip()
        company = request.user.company

        with transaction.atomic():
            entries = KBEntry.objects.filter(
                Q(question__icontains=search_term)
                | Q(answer__icontains=search_term)
            )
            results_count = entries.count()
            QueryLog.objects.create(
                company=company,
                search_term=search_term,
                results_count=results_count,
            )

        results = [
            {
                'id': str(entry.id),
                'question': entry.question,
                'answer': entry.answer,
                'category': entry.category,
            }
            for entry in entries
        ]
        return Response(
            {
                'search': search_term,
                'count': results_count,
                'results': results,
            },
            status=200,
        )


class AdminUsageSummaryView(APIView):
    permission_classes = [IsAdminUser]

    @extend_schema(
        responses={200: AdminUsageSummarySerializer},
        description='Return platform-wide usage statistics. Requires an admin company JWT.',
    )
    def get(self, request):
        total_queries = QueryLog.objects.aggregate(total=Count('id'))['total']
        active_companies = QueryLog.objects.values('company').distinct().count()
        top_search_terms = list(
            QueryLog.objects
            .values('search_term')
            .annotate(count=Count('id'))
            .order_by('-count')[:5]
        )
        return Response(
            {
                'total_queries': total_queries,
                'active_companies': active_companies,
                'top_search_terms': top_search_terms,
            },
            status=200,
        )
