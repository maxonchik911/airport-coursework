from django.contrib import admin
from .models import Airport, Position, Crew, Service, Airplane, Staff, Route, Transit

@admin.register(Airport)
class AirportAdmin(admin.ModelAdmin):
    list_display = ('airport_code', 'name', 'city')
    search_fields = ('airport_code', 'name', 'city')
    list_filter = ('city',)

@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ('name', 'salary')
    search_fields = ('name',)

@admin.register(Crew)
class CrewAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Airplane)
class AirplaneAdmin(admin.ModelAdmin):
    list_display = ('airplane_code', 'airport', 'model', 'capacity')
    list_filter = ('airport',)
    search_fields = ('airplane_code', 'model')

@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'airport', 'position', 'crew', 'service')
    list_filter = ('airport', 'position', 'crew', 'service')
    search_fields = ('full_name', 'person_inn')

@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('id', 'start_airport', 'end_airport', 'airplane', 'departure_time', 'flight_hours', 'total_actual_hours')
    list_filter = ('start_airport', 'end_airport', 'airplane')
    search_fields = ('id',)

@admin.register(Transit)
class TransitAdmin(admin.ModelAdmin):
    list_display = ('route', 'stop_number', 'airport', 'arrival_time', 'departure_time')
    list_filter = ('route', 'airport')

    #фвьшт123

