CREATE OR REPLACE VIEW public.portfolio_returns
AS
WITH joint_universe AS (
	--This should join the tables and create our universe.
	SELECT *
	FROM stocks s
	JOIN returns r ON s.ticker = r.ticker
), change_col AS (
	SELECT
		ticker, date, is_compliant, log_return,
		IIF(is_compliant = TRUE, 'Shariah', 'Conventional') AS universe
	FROM joint_universe
), convert_to_simple AS (
	-- Here we convert our log returns into simple weighted returns.
	SELECT 
		ticker, date, universe,
		(EXP(log_return) - 1) AS simple_return
	FROM change_col
	WHERE log_return IS NOT NULL
		
), agg_returns AS (
	-- So here we've computed the log_returns on a per-date basis I think? Here we sum across the cross-section.
	SELECT 
		date, universe, simple_return
		CAST(1 AS FLOAT)/CAST(COUNT(ticker) AS FLOAT) * (SUM(simple_return))    AS agg_simple_return
		COUNT(ticker) AS n_constituents
	FROM convert_to_simple
	WHERE simple_return IS NOT NULL
), agg_returns_shariah AS (
	SELECT
		date, universe, agg_simple_return, n_constituents
		CAST(1 AS FLOAT)/CAST(COUNT(ticker) AS FLOAT) * (SUM(simple_return))    AS agg_simple_shariah_return
		COUNT(ticker) AS n_constituents_shariah
	FROM agg_returns
	WHERE universe = 'Shariah'
),
SELECT
	--Not too sure what to select here, and from where etc.
	date, universe, agg_simple_return, agg_simple_shariah_return, n_constituents, n_constituents_shariah
FROM agg_simple_shariah_returns
GROUP BY universe
ORDER BY date ASC;

