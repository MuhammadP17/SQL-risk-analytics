--Tests to find failing rows in our view.
select *
from portfolio_returns pr 
where pr.agg_simple_return is null;
--Should return no rows.

--Not sure if this second check is right for the job.
select *
from (

    select
        pr.agg_simple_return

    from portfolio_returns pr
    where pr.agg_simple_return is not null
    group by (date, universe, agg_simple_return)
    having count(*) > 1
)

--Verify shape of the data and constituent counts for the 2 universes.
select count(*), min(n_constituents), max(n_constituents)  from portfolio_returns pr group by pr.universe ;

--Now we verify by date the data
select count(*) from portfolio_returns pr group by pr."date" ;
