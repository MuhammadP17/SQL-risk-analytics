--Tests to find failing rows in our view.
select *
from portfolio_returns pr 
where pr.agg_simple_return is null;


--Test to check for grain uniqueness.
select count(*)
from portfolio_returns pr
group by (date, universe)
having count(*) > 1;


--Verify shape of the data and constituent counts for the Shariah universe.
select count(*), min(n_constituents), max(n_constituents)  from portfolio_returns pr where (pr.universe in ('Shariah')) having (max(n_constituents) > 180 or min(n_constituents) < 179);

--Verify shape of the data and constituent counts for the Conventional universe.
select count(*), min(n_constituents), max(n_constituents)  from portfolio_returns pr where (pr.universe in ('Conventional')) having (max(n_constituents) > 434 or min(n_constituents) < 433);


--Now we verify by date the data (only should be 2 log returns per date.)
select date from portfolio_returns pr group by pr."date" having count(*) != 2;


--Check how many distinct dates we have
select count( distinct date) from portfolio_returns pr having count(distinct date) != 2567;


--Check that none of our dates are weekends
select extract(dow from date) from portfolio_returns pr where( (extract(dow from date) =6) or (extract(dow from date) = 0) );


--Label check for universe column
select pr.universe  from portfolio_returns pr where(universe not in ('Conventional', 'Shariah'));


--Bounds check for conventional universe first.
select pr.date, pr.agg_simple_return, lb, ub
from(
	select
		date,
		min(agg.simple_return) as lb,
		max(agg.simple_return) as ub
		from(
			select
				date,
				(EXP(log_return) - 1) as simple_return
				from "returns" r 
			) as agg
	group by agg.date
	) as sub
join portfolio_returns pr on pr.date = sub.date
where (pr.agg_simple_return <  lb or pr.agg_simple_return > ub) and
pr.universe = 'Conventional';


--Now the bounds check for the Shariah part.
select pr.date, pr.agg_simple_return, lb, ub
from(
	select
		date,
		min(agg.simple_return) as lb,
		max(agg.simple_return) as ub
		from(
			select
				date,
				(EXP(log_return) - 1) as simple_return
				from "returns" r 
				join stocks s on s.ticker = r.ticker
				where s.is_compliant = TRUE
			) as agg
	group by agg.date
	) as sub
join portfolio_returns pr on pr.date = sub.date
where (pr.agg_simple_return <  lb or pr.agg_simple_return > ub) and
pr.universe = 'Shariah';


--Coverage check: Make sure every date in returns appears in the view for both Conventional universe, and no date in the universe is absent from our returns table.
select pr.date
from portfolio_returns pr 
where pr.universe ='Conventional' and not exists(
	select 1
	from "returns" r 
	where (pr."date" = r.date)
);

--Now we do the reverse check for conventional universe.
select r.date
from returns r
where not exists(
	select 1
	from portfolio_returns pr 
	where (r.date = pr.date) and pr.universe ='Conventional'
);



--Now repeat the above 2 tests for Shariah.
select pr.date
from portfolio_returns pr 
where pr.universe ='Shariah' and not exists(
	select 1
	from "returns" r 
	where (pr."date" = r.date)
);

--Now we do the reverse check for shariah universe.
select r.date
from returns r
where not exists(
	select 1
	from portfolio_returns pr 
	where (r.date = pr.date) and pr.universe ='Shariah'
);


--Test to see if distinct counts for tickers agrees in both the base tables and the view.
--Conventional
select dt, n_constituents, pr.date
from(
	select
		date,
		count(distinct ticker) as dt
		from returns r
		group by date
) as tsub
join portfolio_returns pr on pr.date = tsub.date
where (pr.n_constituents != dt) and pr.universe = 'Conventional';


--Shariah
select dt, n_constituents, pr.date
from(
	select
		date,
		count(distinct r.ticker) as dt
		from returns r
		join stocks s on s.ticker = r.ticker
		where s.is_compliant = TRUE
		group by date
) as tsub
join portfolio_returns pr on pr.date = tsub.date
where (pr.n_constituents != dt) and pr.universe = 'Shariah';














