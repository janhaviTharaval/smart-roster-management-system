create table pods (
  id bigint generated always as identity primary key,
  name text not null unique,
  lead_name text not null);
create table employees (
  id bigint generated always as identity primary key,
  name text not null,
  pod_id bigint references pods(id),
  weekly_off text not null,
  preferred_off text,
  max_brands_per_day int not null default 2);
create table brands (
  id bigint generated always as identity primary key,
  name text not null unique);
create table processes (
  id bigint generated always as identity primary key,
  brand_id bigint not null references brands(id) on delete cascade,
  name text not null,
  operating_days text[] not null,
  off_on_holidays boolean not null default false,
  min_staff int not null default 1,
  peak_days text[] not null default '{}',
  peak_min_staff int,
  unique (brand_id, name));
create table assignments (
  id bigint generated always as identity primary key,
  employee_id bigint not null references employees(id) on delete cascade,
  process_id bigint not null references processes(id) on delete cascade,
  is_backup boolean not null default false,
  unique (employee_id, process_id));
create table leaves (
  id bigint generated always as identity primary key,
  employee_id bigint not null references employees(id) on delete cascade,
  leave_date date not null,
  leave_type text not null default 'leave',
  unique (employee_id, leave_date));
create table holidays (
  holiday_date date primary key,
  name text not null);
create table overrides (
  id bigint generated always as identity primary key,
  work_date date not null,
  process_id bigint not null references processes(id) on delete cascade,
  employee_id bigint not null references employees(id) on delete cascade,
  action text not null check (action in ('add','remove')),
  unique (work_date, process_id, employee_id));

alter table pods enable row level security;
alter table employees enable row level security;
alter table brands enable row level security;
alter table processes enable row level security;
alter table assignments enable row level security;
alter table leaves enable row level security;
alter table holidays enable row level security;
alter table overrides enable row level security;
grant all on all tables in schema public to service_role;