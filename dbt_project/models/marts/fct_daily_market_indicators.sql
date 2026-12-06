select
    i.date,
    i.symbol,
    i.open,
    i.high,
    i.low,
    i.close,
    i.volume,
    i.series_id,
    i.dgs10_value,
    i.simple_return,
    i.log_return,
    i.volatility_20d,
    i.volatility_60d,
    i.sma_20,
    i.sma_50,
    i.risk_free_daily,
    i.excess_return
from {{ ref('int_market_indicators') }} as i
inner join {{ ref('dim_asset') }} as a
    on i.symbol = a.symbol