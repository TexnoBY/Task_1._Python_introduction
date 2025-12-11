SELECT r."name", count(s.id) as students_count
FROM myapp.rooms r
join myapp.students s on s.room = r.id
group by r."name";