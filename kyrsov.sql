-- 1. Аэропорты
CREATE TABLE airports (
    id SERIAL PRIMARY KEY,
    airport_code CHAR(3) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL UNIQUE,
    inn VARCHAR(12) NOT NULL UNIQUE,
    address TEXT NOT NULL,
    city VARCHAR(100) NOT NULL,
    CONSTRAINT check_inn CHECK (LENGTH(inn) = 10 OR LENGTH(inn) = 12)
);

-- 2. Должности
CREATE TABLE positions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    salary NUMERIC(10,2) CHECK (salary > 0)
);

-- 3. Экипажи
CREATE TABLE crews (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- 4. Службы
CREATE TABLE services (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- 5. Самолёты (FOREIGN KEY на airports.id)
CREATE TABLE airplanes (
    id SERIAL PRIMARY KEY,
    airport_id INTEGER NOT NULL REFERENCES airports(id),
    airplane_code VARCHAR(20) NOT NULL,
    model VARCHAR(100) NOT NULL,
    capacity INTEGER CHECK (capacity > 0),
    UNIQUE (airport_id, airplane_code)
);

-- 6. Персонал
CREATE TABLE staff (
    id SERIAL PRIMARY KEY,
    airport_id INTEGER NOT NULL REFERENCES airports(id),
    person_inn VARCHAR(12) NOT NULL,
    full_name VARCHAR(200) NOT NULL,
    position_id INTEGER REFERENCES positions(id),
    crew_id INTEGER REFERENCES crews(id),
    service_id INTEGER REFERENCES services(id),
    birth_date DATE,
    hire_date DATE DEFAULT CURRENT_DATE,
    UNIQUE (airport_id, person_inn),
    CONSTRAINT check_age CHECK (EXTRACT(YEAR FROM AGE(birth_date)) >= 18)
);

-- 7. Маршруты (упрощённо, без составного FOREIGN KEY)
CREATE TABLE routes (
    id SERIAL PRIMARY KEY,
    start_airport_id INTEGER NOT NULL REFERENCES airports(id),
    end_airport_id INTEGER NOT NULL REFERENCES airports(id),
    airplane_id INTEGER NOT NULL REFERENCES airplanes(id),
    flight_hours NUMERIC(4,2) CHECK (flight_hours > 0),
    departure_time TIME,
    CONSTRAINT different_airports CHECK (start_airport_id != end_airport_id)
);

-- 8. Транзитные остановки
CREATE TABLE transit (
    id SERIAL PRIMARY KEY,
    route_id INTEGER NOT NULL REFERENCES routes(id) ON DELETE CASCADE,
    stop_number INTEGER CHECK (stop_number > 0),
    airport_id INTEGER NOT NULL REFERENCES airports(id),
    arrival_time TIME,
    departure_time TIME CHECK (departure_time > arrival_time),
    UNIQUE (route_id, stop_number)
);

-- Индексы
CREATE INDEX idx_airports_name ON airports(name);
CREATE INDEX idx_airports_city ON airports(city);
CREATE INDEX idx_staff_name ON staff(full_name);
CREATE INDEX idx_routes_departure ON routes(departure_time);
CREATE INDEX idx_routes_airports ON routes(start_airport_id, end_airport_id);
CREATE INDEX idx_transit_route ON transit(route_id);
CREATE INDEX idx_transit_airport ON transit(airport_id);

-- VIEW (адаптированные под новые имена колонок)
CREATE VIEW active_airports AS
SELECT a.id, a.airport_code, a.name, a.city
FROM airports a
WHERE EXISTS (
    SELECT 1 FROM routes r 
    WHERE r.start_airport_id = a.id 
       OR r.end_airport_id = a.id
);

CREATE VIEW route_details AS
SELECT 
    r.id AS route_id,
    sa.airport_code AS start_airport_code,
    sa.name AS start_airport_name,
    ea.airport_code AS end_airport_code,
    ea.name AS end_airport_name,
    r.flight_hours,
    r.departure_time,
    a.airplane_code,
    a.model AS airplane_model
FROM routes r
JOIN airports sa ON r.start_airport_id = sa.id
JOIN airports ea ON r.end_airport_id = ea.id
JOIN airplanes a ON r.airplane_id = a.id;

CREATE VIEW airport_statistics AS
SELECT 
    a.id,
    a.airport_code,
    a.name,
    a.city,
    COUNT(r.id) AS total_routes_from,
    COALESCE(AVG(r.flight_hours), 0) AS avg_flight_hours
FROM airports a
LEFT JOIN routes r ON a.id = r.start_airport_id
GROUP BY a.id, a.airport_code, a.name, a.city
HAVING COUNT(r.id) >= 0
ORDER BY total_routes_from DESC;

-- Триггер для общей длительности маршрута
ALTER TABLE routes ADD COLUMN total_actual_hours NUMERIC(6,2);

CREATE OR REPLACE FUNCTION update_route_total_hours()
RETURNS TRIGGER AS $$
DECLARE
    direct_hours NUMERIC(6,2);
    transit_hours NUMERIC(6,2);
BEGIN
    direct_hours := NEW.flight_hours;
    
    SELECT COALESCE(SUM(EXTRACT(EPOCH FROM (departure_time - arrival_time))/3600), 0)
    INTO transit_hours
    FROM transit
    WHERE route_id = NEW.id;
    
    UPDATE routes SET total_actual_hours = direct_hours + transit_hours
    WHERE id = NEW.id;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_route_hours_update
AFTER INSERT OR UPDATE OF flight_hours ON routes
FOR EACH ROW
EXECUTE FUNCTION update_route_total_hours();




-- Функция пересчёта для изменений в пересадках
CREATE OR REPLACE FUNCTION recalc_route_on_transit_change()
RETURNS TRIGGER AS $$
DECLARE
    v_route_id INTEGER;
BEGIN
    IF TG_OP = 'DELETE' THEN
        v_route_id = OLD.route_id;
    ELSE
        v_route_id = NEW.route_id;
    END IF;

    UPDATE routes
    SET total_actual_hours = (
        SELECT flight_hours + COALESCE(SUM(
            EXTRACT(EPOCH FROM (departure_time - arrival_time)) / 3600
        ), 0)
        FROM transit
        WHERE route_id = v_route_id
    )
    WHERE id = v_route_id;

    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- Триггер на таблицу transit
DROP TRIGGER IF EXISTS trg_transit_recalc ON transit;
CREATE TRIGGER trg_transit_recalc
AFTER INSERT OR UPDATE OR DELETE ON transit
FOR EACH ROW
EXECUTE FUNCTION recalc_route_on_transit_change();















