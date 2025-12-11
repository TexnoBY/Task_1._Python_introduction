SELECT 
	r."name" ,
	round(avg(extract(year from age(current_timestamp, s.birthday))), 2) as avg_ages 
FROM myapp.rooms r
join myapp.students s on s.room = r.id
group by r."name"
order by r."name" asc
limit 5;