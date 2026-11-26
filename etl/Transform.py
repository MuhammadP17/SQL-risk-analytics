import pandas as pd
import numpy as np
import os

os.makedirs('./processed', exist_ok=True)

df = pd.read_csv('./raw/sp500_cleaned_returns_final.csv')
df = df.rename(columns={'Unnamed: 0':'date'})
df_S = pd.read_csv('./raw/TidalFG_Holdings_SPUS.csv')
S_tickers = df_S['StockTicker'].unique()

#Convert from wide to long.
returns_long = df.melt(
    id_vars=['date'],
    var_name ='ticker',
    value_name ='log_return'
)

print(returns_long.shape)

returns_long['date'] = pd.to_datetime(returns_long['date'], format='%Y-%m-%d').dt.strftime('%Y-%m-%d')
#Date checks to make sure range is correct.
print(returns_long['date'].min())
print(returns_long['date'].max())

#Checks to deal with abonormally large log returns, to check if those are correct.
print(returns_long.nlargest(5, 'log_return'))
print(returns_long.nsmallest(5, 'log_return'))
print(returns_long.loc[abs(returns_long['log_return']) > 0.25, ['date', 'ticker', 'log_return']])

#Now we remove only FOUR rows, as these are factually incorrect, all other extreme events kept.
#The rows are explicitly removed. We also create a separate csv to keep these removed lines in.
r1 = returns_long.loc[(returns_long.ticker == "OXY") & (returns_long.date == "2020-03-12")]
r2 = returns_long.loc[(returns_long.ticker == "OXY") & (returns_long.date == "2020-03-13")]
r3 = returns_long.loc[(returns_long.ticker == "EQT") & (returns_long.date == "2018-11-13")]
r4 = returns_long.loc[(returns_long.ticker == "SMCI") & (returns_long.date == "2020-01-14")]

returns_long.drop(returns_long[(returns_long['ticker'] == 'OXY') & (returns_long['date'] == '2020-03-12')].index, inplace=True)
returns_long.drop(returns_long[(returns_long['ticker'] == 'OXY') & (returns_long['date'] == '2020-03-13')].index, inplace=True)
returns_long.drop(returns_long[(returns_long['ticker'] == 'EQT') & (returns_long['date'] == '2018-11-13')].index, inplace=True)
returns_long.drop(returns_long[(returns_long['ticker'] == 'SMCI') & (returns_long['date'] == '2020-01-14')].index, inplace=True)

corrections = pd.concat([r1, r2, r3, r4], ignore_index=True)
print(corrections)

corrections.to_csv('corrections.csv', index=False)
returns_long.to_csv('./processed/returns.csv', index=False)

#Create a csv with only the stock tickers for our database. I think it'd be better if I combine tickers with is_compliant right here.
tickers = returns_long['ticker'].unique()
print(len(tickers))
is_compliant = np.isin(tickers, S_tickers)
print(is_compliant.sum())
print(returns_long['date'].value_counts())


new_df = pd.DataFrame({'ticker': tickers, 'is_compliant': is_compliant}, columns=['ticker', 'is_compliant'])

new_df.to_csv('./processed/stocks.csv', index=False)


#Then the returns.csv, is just the long csv that I already created no?

#Checks to make sure there is only a 4 row difference present here.
print(returns_long.shape[0])
print(df.shape[0] *(df.shape[1]-1))
print(returns_long.isna().sum())