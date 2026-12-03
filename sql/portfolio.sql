CREATE VIEW portfolio_returns
AS




	WITH per_date_returns (date, universe, agg_log_return) AS (
		SELECT date, log_return
		FROM returns r
	
	)



