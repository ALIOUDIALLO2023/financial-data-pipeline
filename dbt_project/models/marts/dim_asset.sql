select
    symbol,
    max(name) as name,
    max(currency) as currency
from {{ ref('int_market_indicators') }}
group by symbol