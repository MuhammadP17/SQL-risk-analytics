CREATE OR REPLACE VIEW public.portfolio_returns
AS
WITH joint_universe AS (
	--This should join the tables and create our universe.
	SELECT s.is_compliant, r.*
	FROM stocks s
	JOIN returns r ON s.ticker = r.ticker
), convert_to_simple AS (
	-- Here we convert our log returns into simple weighted returns.
	SELECT 
		ticker, date, is_compliant,
		(EXP(log_return) - 1) AS simple_return
	FROM joint_universe
	WHERE log_return IS NOT NULL
		
), agg_returns AS (
	-- So here we aggregate the returns
	SELECT 
		date, 'Conventional' as universe, CAST(1 as FLOAT)/CAST(COUNT(ticker) as FLOAT) * SUM(simple_return) as agg_simple_return, COUNT(*)as n_constituents
		from convert_to_simple
		group by date
		union all
	select
		date, 'Shariah' as universe, CAST(1 as FLOAT)/CAST(COUNT(ticker) as FLOAT)*SUM(simple_return)  as agg_simple_return, COUNT(*) as n_constituents
		from convert_to_simple
		where is_compliant
		group by date
)
SELECT
	--Not too sure what to select here, and from where etc.
	date, universe, agg_simple_return, n_constituents
	from agg_returns
	order by date;



  --Checks come later, Bounds to make sure weighted means don't fall outside min/max of the stocks. And Independence of results.
