--Tests to find failing rows in our view.
select *
from portfolio_returns pr 
where pr.agg_simple_return is null;
--Should return no rows.

--Test to check for grain uniqueness.
select *
from (

    select 
        count(*)

    from portfolio_returns pr
    group by (date, universe)
    having count(*) > 1
);

--Verify shape of the data and constituent counts for the 2 universes.
select count(*), min(n_constituents), max(n_constituents)  from portfolio_returns pr group by pr.universe  having (max(n_constituents) > 434 or min(n_constituents) < 179);

--Now we verify by date the data (only should be 2 log returns per date.)
select count(*) from portfolio_returns pr group by pr."date" having count(*) != 2;

--Check how many distinct dates we have
select count( distinct date) from portfolio_returns pr group by pr."date" having count(*) > 2;

--Check that none of our dates are weekends
select extract(dow from date) from portfolio_returns pr where( (extract(dow from date) =6) or (extract(dow from date) = 0) );

--Label check for universe column
select pr.universe  from portfolio_returns pr where(universe not in ('Conventional', 'Shariah'));

--Check if we averaged our logs or if we done it correctly.
