from django.shortcuts import render
from django.db.models import Sum, Avg, Count, F, Q
from core.models import *
from django.views.generic.edit import CreateView
from django.urls import reverse_lazy
from django.views.generic import ListView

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


class MaintenanceCreateView(CreateView):
    model = MaintenanceLog
    fields = ['description', 'cost']
    template_name = 'core/maintenance_form.html'

    def form_valid(self, form):
        form.instance.asset = Asset.objects.get(pk=self.kwargs['pk'])
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('asset-list')


class AssetListView(ListView):
    model = Asset
    template_name = 'core/asset_list.html'
    context_object_name = 'assets'

    def get_queryset(self):
        return Asset.objects.annotate(
            repair_total=Sum('maintenance_logs__cost')
        )
