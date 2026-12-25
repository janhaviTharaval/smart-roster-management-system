-- Sample data. Run once after schema.sql. Warning: clears existing data.
truncate pods, employees, brands, processes, assignments, leaves, holidays, overrides
  restart identity cascade;

insert into pods (name, lead_name) values
 ('Pod A','Riya'), ('Pod B','Karan'), ('Pod C','Meera'), ('Pod D','Sahil');

insert into employees (name, pod_id, weekly_off, preferred_off)
select name, ((n-1) % 4) + 1,
  (array['Sun','Mon','Tue','Wed','Thu','Fri','Sat'])[((n-1) % 7)::int + 1], 'Sun'
from unnest(array['Asha','Neha','Amit','Priya','Rahul','Sneha','Vikram','Pooja',
 'Arjun','Kavya','Rohan','Isha','Nikhil','Divya','Manish','Tanvi','Yash','Anjali',
 'Harsh','Simran','Omkar','Shruti','Aditya','Nisha','Varun','Sakshi','Kunal',
 'Ritu','Deepak','Mansi','Sameer','Payal']) with ordinality as t(name, n)
order by n;

insert into brands (name)
select 'Brand ' || n from generate_series(1,25) n;

insert into processes (brand_id, name, operating_days, off_on_holidays)
select id, 'CS',
  case when id % 3 = 2 then '{Mon,Tue,Wed,Thu,Fri,Sat}'::text[]
       else '{Mon,Tue,Wed,Thu,Fri,Sat,Sun}'::text[] end,
  id % 3 <> 0
from brands order by id;

insert into processes (brand_id, name, operating_days, off_on_holidays)
select id, (array['ACC','NDR','Retention'])[(id % 3)::int + 1],
  '{Mon,Tue,Wed,Thu,Fri,Sat}', true
from brands where id <= 20 order by id;

insert into processes (brand_id, name, operating_days, off_on_holidays)
select b, p, '{Mon,Tue,Wed,Thu,Fri,Sat}', true
from (values (21,'ACC'),(21,'NDR'),(22,'ACC'),(22,'NDR'),
             (23,'ACC'),(24,'ACC'),(25,'NDR')) v(b,p);

insert into assignments (employee_id, process_id)
select brand_id, id from processes where brand_id <= 20;

insert into assignments (employee_id, process_id, is_backup)
select 21 + (brand_id - 1) % 12, id, true
from processes where brand_id <= 18;

insert into assignments (employee_id, process_id)
select v.e, p.id
from (values (21,21,'CS'),(22,21,'CS'),(22,21,'ACC'),(23,21,'NDR'),
 (24,22,'CS'),(25,22,'CS'),(25,22,'ACC'),(26,22,'NDR'),
 (27,23,'CS'),(28,23,'CS'),(28,23,'ACC'),
 (29,24,'CS'),(30,24,'ACC'),
 (31,25,'CS'),(32,25,'CS'),(32,25,'NDR')) v(e,b,p_name)
join processes p on p.brand_id = v.b and p.name = v.p_name;

insert into assignments (employee_id, process_id, is_backup)
select distinct a.employee_id, p.id, true
from processes p
join processes p2 on p2.brand_id = p.brand_id
join assignments a on a.process_id = p2.id
where p.brand_id > 20
on conflict do nothing;

update processes set min_staff = 2 where brand_id = 21 and name = 'CS';
update processes set peak_days = '{Mon}', peak_min_staff = 2
where brand_id = 22 and name = 'CS';

insert into holidays values
 ('2027-01-01','New Year'), ('2027-01-26','Republic Day');

insert into leaves (employee_id, leave_date) values
 (1,'2027-01-08'), (19,'2027-01-14'), (21,'2027-01-11');

update brands set name = v.name
from (values
 (1,'GlowNest'), (2,'FitOrbit'), (3,'UrbanLoom'), (4,'PureSip'), (5,'PetPantry'),
 (6,'KidKraft'), (7,'SoleStreet'), (8,'BrewBarn'), (9,'HomeHue'), (10,'SnackSprout'),
 (11,'LeafLane'), (12,'GearGrove'), (13,'SilkSaga'), (14,'NutriNook'), (15,'TechTrail'),
 (16,'BloomBox'), (17,'SpiceRoute'), (18,'CozyCotton'), (19,'AquaAura'), (20,'CraftCove'),
 (21,'MegaMart Co'), (22,'StyleSprint'), (23,'FreshFold'), (24,'PlayPeak'), (25,'ZenZest')
) as v(id, name)
where brands.id = v.id;