from django.shortcuts import render
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Airport

from .models import Airport, Route
from django.db.models import Q

from .forms import RouteForm, TransitFormSet
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages


def airport_list(request):
    airports = Airport.objects.all().order_by('airport_code')

    # ---------- ПОИСК ----------
    search_query = request.GET.get('search', '')
    if search_query:
        airports = airports.filter(
            Q(name__icontains=search_query) |
            Q(city__icontains=search_query) |
            Q(airport_code__icontains=search_query)
        )

    # ---------- СОРТИРОВКА ----------
    sort_by = request.GET.get('sort', 'airport_code')
    if sort_by == 'name':
        airports = airports.order_by('name')
    elif sort_by == 'city':
        airports = airports.order_by('city')
    elif sort_by == 'airport_code':
        airports = airports.order_by('airport_code')
    else:
        airports = airports.order_by(sort_by)

    # ---------- ПАГИНАЦИЯ ----------
    paginator = Paginator(airports, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
    }
    return render(request, 'airport_app/airport_list.html', context)


def route_list(request):
    routes = Route.objects.select_related('start_airport', 'end_airport', 'airplane').all()

    # Фильтр по аэропорту вылета
    airport_filter = request.GET.get('airport', '')
    if airport_filter:
        routes = routes.filter(start_airport__airport_code=airport_filter)

    # Поиск по городам
    search = request.GET.get('search', '')
    if search:
        routes = routes.filter(
            Q(start_airport__city__icontains=search) |
            Q(end_airport__city__icontains=search)
        )

    # Сортировка
    sort_by = request.GET.get('sort', 'id')
    if sort_by == 'start':
        routes = routes.order_by('start_airport__airport_code')
    elif sort_by == 'end':
        routes = routes.order_by('end_airport__airport_code')
    elif sort_by == 'time':
        routes = routes.order_by('departure_time')
    else:
        routes = routes.order_by('id')

    # Пагинация
    paginator = Paginator(routes, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Список аэропортов для фильтра
    airports = Airport.objects.all().order_by('airport_code')

    context = {
        'page_obj': page_obj,
        'airports': airports,
        'airport_filter': airport_filter,
        'search': search,
        'sort_by': sort_by,
    }
    return render(request, 'airport_app/route_list.html', context)


def route_create(request):
    if request.method == 'POST':
        form = RouteForm(request.POST)
        formset = TransitFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            route = form.save()
            formset.instance = route
            formset.save()
            messages.success(request, 'Маршрут и пересадки успешно добавлены!')
            return redirect('route_list')
        else:
            messages.error(request, 'Ошибка в форме. Проверьте данные.')
    else:
        form = RouteForm()
        formset = TransitFormSet()

    return render(request, 'airport_app/route_form.html', {
        'form': form,
        'formset': formset,
    })


from .models import Airport, Route


def report_destination(request):
    airports = Airport.objects.all().order_by('airport_code')
    selected_airport = request.GET.get('airport')
    routes = []

    if selected_airport:
        routes = Route.objects.filter(end_airport_id=selected_airport).select_related('start_airport', 'end_airport',
                                                                                      'airplane')

    context = {
        'airports': airports,
        'selected_airport': selected_airport,
        'routes': routes,
    }
    return render(request, 'airport_app/report_destination.html', context)


from django.utils import timezone


def report_nearest(request):
    now = timezone.localtime().time()
    filter_type = request.GET.get('filter', 'future')

    # Берём все маршруты
    routes = Route.objects.select_related('start_airport', 'end_airport', 'airplane').all()

    # Превращаем в список и фильтруем в Python (а не в шаблоне)
    route_list = list(routes)

    future_routes = []
    past_routes = []

    for route in route_list:
        if route.departure_time >= now:
            future_routes.append(route)
        else:
            past_routes.append(route)

    if filter_type == 'future':
        routes = future_routes
    elif filter_type == 'past':
        routes = past_routes
    else:
        routes = route_list

    context = {
        'routes': routes,
        'filter_type': filter_type,
        'now': now,
        'future_count': len(future_routes),
        'past_count': len(past_routes),
        'all_count': len(route_list),
    }
    return render(request, 'airport_app/report_nearest.html', context)


from django.db.models import Count, Avg


def report_statistics(request):
    stats = Airport.objects.annotate(
        total_routes=Count('routes_from'),
        avg_flight_hours=Avg('routes_from__flight_hours')
    ).order_by('-total_routes')

    # Итоговые данные
    total_all_routes = sum(stat.total_routes for stat in stats)
    avg_all_hours = stats.aggregate(Avg('avg_flight_hours'))['avg_flight_hours__avg']

    context = {
        'stats': stats,
        'total_all_routes': total_all_routes,
        'avg_all_hours': avg_all_hours,
    }
    return render(request, 'airport_app/report_statistics.html', context)



def index(request):
    return render(request, 'airport_app/index.html')

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Airport

def airport_create(request):
    if request.method == 'POST':
        airport = Airport(
            airport_code=request.POST.get('airport_code'),
            name=request.POST.get('name'),
            inn=request.POST.get('inn'),
            address=request.POST.get('address'),
            city=request.POST.get('city')
        )
        airport.save()
        messages.success(request, 'Аэропорт добавлен')
        return redirect('airport_list')
    return render(request, 'airport_app/airport_form.html')

def airport_edit(request, pk):
    airport = get_object_or_404(Airport, id=pk)
    if request.method == 'POST':
        airport.airport_code = request.POST.get('airport_code')
        airport.name = request.POST.get('name')
        airport.inn = request.POST.get('inn')
        airport.address = request.POST.get('address')
        airport.city = request.POST.get('city')
        airport.save()
        messages.success(request, 'Аэропорт обновлён')
        return redirect('airport_list')
    return render(request, 'airport_app/airport_form.html', {'airport': airport})

def airport_delete(request, pk):
    airport = get_object_or_404(Airport, id=pk)
    if request.method == 'POST':
        airport.delete()
        messages.success(request, 'Аэропорт удалён')
        return redirect('airport_list')
    return render(request, 'airport_app/airport_confirm_delete.html', {'airport': airport})


from .models import Staff, Position, Crew, Service


def staff_list(request):
    staff_list = Staff.objects.select_related('airport', 'position', 'crew', 'service').all()

    # Поиск по ФИО
    search = request.GET.get('search', '')
    if search:
        staff_list = staff_list.filter(full_name__icontains=search)

    # Фильтр по аэропорту
    airport_filter = request.GET.get('airport', '')
    if airport_filter:
        staff_list = staff_list.filter(airport__airport_code=airport_filter)

    # Пагинация
    paginator = Paginator(staff_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    airports = Airport.objects.all().order_by('airport_code')

    return render(request, 'airport_app/staff_list.html', {
        'page_obj': page_obj,
        'airports': airports,
        'search': search,
        'airport_filter': airport_filter,
    })


def staff_create(request):
    if request.method == 'POST':
        staff = Staff(
            airport_id=request.POST.get('airport'),
            person_inn=request.POST.get('person_inn'),
            full_name=request.POST.get('full_name'),
            position_id=request.POST.get('position') or None,
            crew_id=request.POST.get('crew') or None,
            service_id=request.POST.get('service') or None,
            birth_date=request.POST.get('birth_date') or None,
            hire_date=request.POST.get('hire_date') or None,
        )
        staff.save()
        messages.success(request, 'Сотрудник добавлен')
        return redirect('staff_list')

    airports = Airport.objects.all()
    positions = Position.objects.all()
    crews = Crew.objects.all()
    services = Service.objects.all()

    return render(request, 'airport_app/staff_form.html', {
        'airports': airports,
        'positions': positions,
        'crews': crews,
        'services': services,
    })


def staff_edit(request, pk):
    staff = get_object_or_404(Staff, id=pk)

    if request.method == 'POST':
        staff.airport_id = request.POST.get('airport')
        staff.person_inn = request.POST.get('person_inn')
        staff.full_name = request.POST.get('full_name')
        staff.position_id = request.POST.get('position') or None
        staff.crew_id = request.POST.get('crew') or None
        staff.service_id = request.POST.get('service') or None
        staff.birth_date = request.POST.get('birth_date') or None
        staff.hire_date = request.POST.get('hire_date') or None
        staff.save()
        messages.success(request, 'Сотрудник обновлён')
        return redirect('staff_list')

    airports = Airport.objects.all()
    positions = Position.objects.all()
    crews = Crew.objects.all()
    services = Service.objects.all()

    return render(request, 'airport_app/staff_form.html', {
        'staff': staff,
        'airports': airports,
        'positions': positions,
        'crews': crews,
        'services': services,
    })


def staff_delete(request, pk):
    staff = get_object_or_404(Staff, id=pk)
    if request.method == 'POST':
        staff.delete()
        messages.success(request, 'Сотрудник удалён')
        return redirect('staff_list')
    return render(request, 'airport_app/staff_confirm_delete.html', {'staff': staff})


def route_detail(request, pk):
    route = get_object_or_404(Route, id=pk)
    transits = route.transits.all().order_by('stop_number')
    return render(request, 'airport_app/route_detail.html', {
        'route': route,
        'transits': transits,
    })