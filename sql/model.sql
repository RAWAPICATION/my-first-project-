CREATE VIEW daily AS
WITH sales AS (
    SELECT date, COUNT(*) AS sold, SUM(room_revenue) AS room_revenue,
           SUM(ancillary) AS ancillary, SUM(commission) AS commission,
           SUM(variable_cost) AS variable_cost
    FROM room_nights GROUP BY date
), labor AS (
    SELECT date, SUM(labor_cost) AS labor_cost
    FROM housekeeping GROUP BY date
), totals AS (
    SELECT i.date, i.available, i.fixed_cost, COALESCE(s.sold, 0) AS sold,
           COALESCE(s.room_revenue, 0) AS room_revenue,
           COALESCE(s.ancillary, 0) AS ancillary, COALESCE(s.commission, 0) AS commission,
           COALESCE(s.variable_cost, 0) AS variable_cost, COALESCE(l.labor_cost, 0) AS labor_cost
    FROM inventory i LEFT JOIN sales s USING (date) LEFT JOIN labor l USING (date)
)
SELECT *, room_revenue + ancillary AS total_revenue,
       room_revenue + ancillary - fixed_cost - commission - variable_cost - labor_cost AS profit
FROM totals;

CREATE VIEW channel_daily AS
WITH cohort AS (
    SELECT arrival AS date, channel, COUNT(*) AS bookings,
           SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) AS cancellations
    FROM bookings GROUP BY arrival, channel
), sales AS (
    SELECT n.date, b.channel, COUNT(*) AS sold, SUM(n.room_revenue) AS room_revenue,
           SUM(n.commission) AS commission
    FROM room_nights n JOIN bookings b USING (booking_id) GROUP BY n.date, b.channel
), grain AS (
    SELECT date, channel FROM cohort UNION SELECT date, channel FROM sales
)
SELECT g.date, g.channel, COALESCE(c.bookings, 0) AS bookings,
       COALESCE(c.cancellations, 0) AS cancellations, COALESCE(s.sold, 0) AS sold,
       COALESCE(s.room_revenue, 0) AS room_revenue, COALESCE(s.commission, 0) AS commission
FROM grain g LEFT JOIN cohort c USING (date, channel) LEFT JOIN sales s USING (date, channel);

CREATE VIEW task_daily AS
SELECT date, task, COUNT(*) AS tasks, SUM(minutes) AS minutes,
       SUM(delayed) AS delayed, SUM(labor_cost) AS labor_cost
FROM housekeeping GROUP BY date, task;
