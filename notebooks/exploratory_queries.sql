SELECT COUNT(*) FROM companies;

SELECT COUNT(*) FROM profitandloss;

SELECT COUNT(*) FROM balancesheet;

SELECT COUNT(*) FROM cashflow;

SELECT COUNT(*) FROM stock_prices;

SELECT company_id, COUNT(*)
FROM profitandloss
GROUP BY company_id
ORDER BY COUNT(*) DESC;

SELECT broad_sector, COUNT(*)
FROM sectors
GROUP BY broad_sector;

SELECT company_id, MAX(year)
FROM profitandloss
GROUP BY company_id;

SELECT company_id, MAX(year)
FROM balancesheet
GROUP BY company_id;

SELECT company_id, MAX(year)
FROM cashflow
GROUP BY company_id;