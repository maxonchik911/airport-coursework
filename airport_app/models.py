from django.db import models

# 1. Аэропорты
class Airport(models.Model):
    airport_code = models.CharField(max_length=3, unique=True)
    name = models.CharField(max_length=200, unique=True)
    inn = models.CharField(max_length=12, unique=True)
    address = models.TextField()
    city = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'airports'

    def __str__(self):
        return f"{self.airport_code} - {self.name}"


# 2. Должности
class Position(models.Model):
    name = models.CharField(max_length=100, unique=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        managed = False
        db_table = 'positions'

    def __str__(self):
        return self.name


# 3. Экипажи
class Crew(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        managed = False
        db_table = 'crews'

    def __str__(self):
        return self.name


# 4. Службы
class Service(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        managed = False
        db_table = 'services'

    def __str__(self):
        return self.name


# 5. Самолёты
class Airplane(models.Model):
    airport = models.ForeignKey(Airport, on_delete=models.CASCADE, db_column='airport_id')
    airplane_code = models.CharField(max_length=20)
    model = models.CharField(max_length=100)
    capacity = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'airplanes'
        unique_together = [['airport', 'airplane_code']]

    def __str__(self):
        return f"{self.airplane_code} - {self.model}"


# 6. Персонал
class Staff(models.Model):
    airport = models.ForeignKey(Airport, on_delete=models.CASCADE, db_column='airport_id')
    person_inn = models.CharField(max_length=12)
    full_name = models.CharField(max_length=200)
    position = models.ForeignKey(Position, on_delete=models.SET_NULL, null=True, db_column='position_id')
    crew = models.ForeignKey(Crew, on_delete=models.SET_NULL, null=True, db_column='crew_id')
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, db_column='service_id')
    birth_date = models.DateField(null=True, blank=True)
    hire_date = models.DateField()

    class Meta:
        managed = False
        db_table = 'staff'
        unique_together = [['airport', 'person_inn']]

    def __str__(self):
        return self.full_name


# 7. Маршруты
class Route(models.Model):
    start_airport = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name='routes_from', db_column='start_airport_id')
    end_airport = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name='routes_to', db_column='end_airport_id')
    airplane = models.ForeignKey(Airplane, on_delete=models.CASCADE, db_column='airplane_id')
    flight_hours = models.DecimalField(max_digits=4, decimal_places=2)
    departure_time = models.TimeField()
    total_actual_hours = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'routes'

    def __str__(self):
        return f"{self.id}: {self.start_airport.airport_code} → {self.end_airport.airport_code}"


# 8. Транзитные остановки
class Transit(models.Model):
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='transits', db_column='route_id')
    stop_number = models.IntegerField()
    airport = models.ForeignKey(Airport, on_delete=models.CASCADE, db_column='airport_id')
    arrival_time = models.TimeField()
    departure_time = models.TimeField()

    class Meta:
        managed = False
        db_table = 'transit'
        unique_together = [['route', 'stop_number']]

    def __str__(self):
        return f"{self.route.id}: остановка {self.stop_number} - {self.airport.airport_code}"