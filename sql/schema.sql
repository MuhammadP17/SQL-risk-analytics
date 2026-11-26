-- public.stocks definition

-- Drop table

DROP TABLE IF EXISTS public."returns";
DROP TABLE IF EXISTS public.stocks;

CREATE TABLE public.stocks (
	ticker text NOT NULL,
	is_compliant bool NOT NULL,
	CONSTRAINT stocks_pk PRIMARY KEY (ticker)
);

-- public."returns" definition

-- Drop table



CREATE TABLE public."returns" (
	"date" date NOT NULL,
	log_return float8 NOT NULL,
	ticker text NOT NULL,
	CONSTRAINT returns_pk PRIMARY KEY (date, ticker)
);


-- public."returns" foreign keys

ALTER TABLE public."returns" ADD CONSTRAINT ticker_fk FOREIGN KEY (ticker) REFERENCES public.stocks(ticker) ON DELETE RESTRICT ON UPDATE CASCADE;