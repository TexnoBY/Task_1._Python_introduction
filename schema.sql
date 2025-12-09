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