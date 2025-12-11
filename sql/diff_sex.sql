SELECT 
    r."name"
FROM myapp.rooms r
JOIN myapp.students s ON s.room = r.id
GROUP BY r."name"
having count(distinct s.sex) > 1
order by r."name" 