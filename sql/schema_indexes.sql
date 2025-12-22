DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS rooms;

CREATE TABLE rooms (
    id INT PRIMARY KEY,
    name TEXT
);

CREATE TABLE students (
    id INT PRIMARY KEY,
    name TEXT,
    birthday TIMESTAMP, 
    sex CHAR(1) CHECK (sex IN ('M', 'F')),
    room_id INT,
    FOREIGN KEY (room_id) REFERENCES rooms(id) 
);

CREATE INDEX idx_students_room_id ON students(room_id);
CREATE INDEX idx_students_room_id_sex ON students(room_id, sex);
