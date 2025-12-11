CREATE SCHEMA IF NOT EXISTS myapp;

SET search_path TO myapp, public;
-- Create rooms table
CREATE TABLE IF NOT EXISTS myapp.rooms (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE
);

-- Create students table
CREATE TABLE IF NOT EXISTS myapp.students (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    birthday TIMESTAMP NOT NULL,
    room INTEGER REFERENCES myapp.rooms(id) ON DELETE SET NULL,
    sex CHAR(1) CHECK (sex IN ('M', 'F'))
);

CREATE INDEX IF NOT EXISTS idx_students_room ON myapp.students(room);
CREATE INDEX IF NOT EXISTS idx_students_birthday ON myapp.students(birthday);
CREATE INDEX IF NOT EXISTS idx_students_sex ON myapp.students(sex);

-- Stored procedures for analytics queries

-- Procedure: Get rooms with student count
CREATE OR REPLACE FUNCTION myapp.get_rooms_with_student_count()
RETURNS TABLE(room_name VARCHAR, students_count BIGINT) AS $$
BEGIN
    RETURN QUERY
    SELECT r.name, count(s.id) as students_count
    FROM myapp.rooms r
    JOIN myapp.students s ON s.room = r.id
    GROUP BY r.name;
END;
$$ LANGUAGE plpgsql;

-- Procedure: Get 5 rooms with lowest average age
CREATE OR REPLACE FUNCTION myapp.get_5_rooms_with_lowest_avg_age()
RETURNS TABLE(room_name VARCHAR, avg_age NUMERIC) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        r.name,
        round(avg(extract(year from age(current_timestamp, s.birthday))), 2) as avg_age 
    FROM myapp.rooms r
    JOIN myapp.students s ON s.room = r.id
    GROUP BY r.name
    ORDER BY r.name ASC
    LIMIT 5;
END;
$$ LANGUAGE plpgsql;

-- Procedure: Get 5 rooms with maximum age difference
CREATE OR REPLACE FUNCTION myapp.get_5_rooms_with_max_age_diff()
RETURNS TABLE(room_name VARCHAR, age_diff NUMERIC) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        r.name,
        max(extract(year from age(current_timestamp, s.birthday))) - 
        min(extract(year from age(current_timestamp, s.birthday))) as age_diff
    FROM myapp.rooms r
    JOIN myapp.students s ON s.room = r.id
    GROUP BY r.name 
    ORDER BY age_diff DESC
    LIMIT 5;
END;
$$ LANGUAGE plpgsql;

-- Procedure: Get rooms with different sexes
CREATE OR REPLACE FUNCTION myapp.get_rooms_with_diff_sex()
RETURNS TABLE(room_name VARCHAR) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        r.name
    FROM myapp.rooms r
    JOIN myapp.students s ON s.room = r.id
    GROUP BY r.name
    HAVING count(distinct s.sex) > 1
    ORDER BY r.name;
END;
$$ LANGUAGE plpgsql;