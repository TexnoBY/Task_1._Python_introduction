SELECT 
    r."name",
    max(extract(year from age(current_timestamp, s.birthday))) - 
    min(extract(year from age(current_timestamp, s.birthday))) age_diff
FROM myapp.rooms r
JOIN myapp.students s ON s.room = r.id
GROUP BY r."name" 
order by age_diff desc
limit 5