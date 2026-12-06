select
    date,
    symbol,
    count(*) as row_count
from {{ ref('fct_daily_market_indicators') }}
group by date, symbol
having count(*) > 1