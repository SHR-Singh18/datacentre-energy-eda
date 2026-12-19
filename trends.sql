WITH measures AS (
    SELECT year, dc, other, total,
           100.0 * dc / total AS share_pct,
           dc - LAG(dc) OVER w AS dc_change,
           total - LAG(total) OVER w AS grid_change,
           LAG(dc) OVER w AS previous_dc,
           q1 + q2 + q3 + q4 - dc AS quarter_gap,
           dc + other - total AS component_gap
    FROM energy
    WINDOW w AS (ORDER BY year)
)
SELECT year, dc, other, total, ROUND(share_pct, 3) AS share_pct,
       dc_change, grid_change, ROUND(100.0 * dc_change / previous_dc, 2) AS yoy_pct,
       quarter_gap, component_gap
FROM measures ORDER BY year;
