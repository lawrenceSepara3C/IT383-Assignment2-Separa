from django.shortcuts import render
from django.db.models import Sum, Avg, Count, F, Q
from core.models import *
# Create your views here.


def dashboard_view(request):
    stats = Project.objects.aggregate(
        total_budget=Sum('budget'),
        avg_budget=Avg('budget'),
        project_count=Count('id')
    )

    recent_assets = Asset.objects.select_related('assigned_to').all()[:5]

    cost_by_department = list(
        Department.objects
        .annotate(total_cost=Sum('user__assets__repair_cost'))
        .values('name', 'total_cost')
        .order_by('name')
    )

    context = {
        'stats': stats,
        'recent_assets': recent_assets,
        'cost_by_department': cost_by_department,
    }

    return render(request, 'core/dashboard.html', context)
