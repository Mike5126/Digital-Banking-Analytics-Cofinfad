-- Run in DigitalBanking, schema dbo. Each numbered statement is independent.
-- Q01 Control totals
SELECT COUNT(*) AS n,COUNT(DISTINCT customer_id) AS customers,SUM(amount) AS cop FROM FactTransaction;
-- Q02 Orphan transactions
SELECT COUNT(*) AS orphans FROM FactTransaction t LEFT JOIN DimCustomer c ON c.customer_id=t.customer_id WHERE c.customer_id IS NULL;
-- Q03 Repeated rows
SELECT [type],SUM(repeat_after_first) AS repeated_rows FROM FactTransaction GROUP BY [type];
-- Q04 Customer reconciliation
WITH g AS (SELECT customer_id,COUNT(*) AS n,SUM(amount) AS cop FROM FactTransaction GROUP BY customer_id)
SELECT COUNT(*) AS mismatches FROM FactCustomerSnapshot s LEFT JOIN g ON g.customer_id=s.customer_id WHERE g.n IS NULL OR g.n<>s.tx_count OR g.cop<>s.total_tx_volume;
-- Q05 Missing credit utilization by card ownership
SELECT CASE WHEN h.customer_id IS NULL THEN 0 ELSE 1 END AS has_card,COUNT(*) AS n,COUNT(*)-COUNT(s.credit_utilization_ratio) AS missing FROM FactCustomerSnapshot s LEFT JOIN FactHolding h ON h.customer_id=s.customer_id AND h.product='credit_card' GROUP BY CASE WHEN h.customer_id IS NULL THEN 0 ELSE 1 END;
-- Q06 Age
SELECT age_group,COUNT(*) AS n FROM DimCustomer GROUP BY age_group ORDER BY n DESC;
-- Q07 Location
SELECT location,COUNT(*) AS n FROM DimCustomer GROUP BY location ORDER BY n DESC;
-- Q08 Acquisition
SELECT acquisition_channel,COUNT(*) AS n FROM DimCustomer GROUP BY acquisition_channel ORDER BY n DESC;
-- Q09 Income by occupation
SELECT occupation,income_bracket,COUNT(*) AS n FROM DimCustomer GROUP BY occupation,income_bracket ORDER BY occupation,n DESC;
-- Q10 No observed transaction
SELECT COUNT(*) AS no_activity FROM DimCustomer c WHERE NOT EXISTS (SELECT 1 FROM FactTransaction t WHERE t.customer_id=c.customer_id);
-- Q11 Monthly KPIs
SELECT d.year_month,COUNT(*) AS n,COUNT(DISTINCT t.customer_id) AS active_customers,SUM(t.amount) AS cop,AVG(1.0*t.amount) AS avg_ticket FROM FactTransaction t JOIN DimDate d ON t.[date]=d.[date] GROUP BY d.year_month ORDER BY d.year_month;
-- Q12 Mix
SELECT [type],COUNT(*) AS n,SUM(amount) AS cop,1.0*SUM(amount)/SUM(SUM(amount)) OVER() AS share_cop FROM FactTransaction GROUP BY [type] ORDER BY cop DESC;
-- Q13 Monthly volume growth
WITH m AS (SELECT year_month,SUM(amount) AS cop FROM FactTransaction t JOIN DimDate d ON d.[date]=t.[date] GROUP BY year_month),
p AS (SELECT *,LAG(cop) OVER(ORDER BY year_month) AS prev_cop FROM m)
SELECT *,1.0*(cop-prev_cop)/NULLIF(prev_cop,0) AS growth FROM p ORDER BY year_month;
-- Q14 Weekday mix
SELECT weekday_iso,[type],COUNT(*) AS n,SUM(amount) AS cop FROM FactTransaction t JOIN DimDate d ON d.[date]=t.[date] GROUP BY weekday_iso,[type] ORDER BY weekday_iso,[type];
-- Q15 Highest volume days
WITH g AS (SELECT [date],SUM(amount) AS cop FROM FactTransaction GROUP BY [date]), r AS (SELECT *,RANK() OVER(ORDER BY cop DESC) AS pos FROM g) SELECT * FROM r WHERE pos<=10 ORDER BY pos;
-- Q16 Recency distribution
SELECT activity_group,COUNT(*) AS n,AVG(1.0*recency_days) AS avg_days FROM FactCustomerSnapshot GROUP BY activity_group;
-- Q17 Frequency
SELECT tx_count,COUNT(*) AS customers FROM FactCustomerSnapshot GROUP BY tx_count ORDER BY tx_count;
-- Q18 Monetary concentration in top 10 percent by rank
WITH g AS (SELECT total_tx_volume,NTILE(10) OVER(ORDER BY total_tx_volume DESC,customer_id) AS bucket FROM FactCustomerSnapshot)
SELECT bucket,COUNT(*) AS n,SUM(total_tx_volume) AS cop,1.0*SUM(total_tx_volume)/SUM(SUM(total_tx_volume)) OVER() AS share_cop FROM g GROUP BY bucket ORDER BY bucket;
-- Q19 Relative frequency and monetary positions, keeping ties
WITH g AS (SELECT PERCENT_RANK() OVER(ORDER BY tx_count) AS f,PERCENT_RANK() OVER(ORDER BY total_tx_volume) AS m FROM FactCustomerSnapshot)
SELECT COUNT(*) AS both_high FROM g WHERE f>=0.8 AND m>=0.8;
-- Q20 Recency and frequency screen, separate from Python quintiles
SELECT activity_group,COUNT(*) AS n,SUM(total_tx_volume) AS cop FROM FactCustomerSnapshot WHERE tx_count>=30 GROUP BY activity_group;
-- Q21 Logins and frequency
SELECT app_logins_frequency,COUNT(*) AS n,AVG(1.0*tx_count) AS avg_tx FROM FactCustomerSnapshot GROUP BY app_logins_frequency ORDER BY app_logins_frequency;
-- Q22 Feature breadth
SELECT feature_usage_diversity,COUNT(*) AS n,AVG(1.0*satisfaction_score) AS avg_score FROM FactCustomerSnapshot GROUP BY feature_usage_diversity;
-- Q23 Bill pay
SELECT bill_payment_user,COUNT(*) AS n,AVG(1.0*tx_count) AS avg_tx FROM FactCustomerSnapshot GROUP BY bill_payment_user;
-- Q24 Automatic savings
SELECT auto_savings_enabled,COUNT(*) AS n,AVG(1.0*products_owned) AS avg_products FROM FactCustomerSnapshot GROUP BY auto_savings_enabled;
-- Q25 Digital activity
SELECT activity_group,COUNT(*) AS n,AVG(1.0*app_logins_frequency) AS avg_logins FROM FactCustomerSnapshot GROUP BY activity_group;
-- Q26 Product penetration
SELECT product,COUNT(*) AS holders,1.0*COUNT(*)/(SELECT COUNT(*) FROM DimCustomer) AS penetration FROM FactHolding GROUP BY product ORDER BY holders DESC;
-- Q27 Product count
SELECT products_owned,COUNT(*) AS n FROM FactCustomerSnapshot GROUP BY products_owned ORDER BY products_owned;
-- Q28 Product pairs
SELECT a.product AS product_a,b.product AS product_b,COUNT(*) AS n FROM FactHolding a JOIN FactHolding b ON a.customer_id=b.customer_id AND a.product<b.product GROUP BY a.product,b.product ORDER BY n DESC;
-- Q29 Savings without a card
SELECT COUNT(*) AS research_pool FROM FactHolding a WHERE a.product='savings_account' AND NOT EXISTS(SELECT 1 FROM FactHolding b WHERE b.customer_id=a.customer_id AND b.product='credit_card');
-- Q30 Card penetration by income
SELECT income_bracket,COUNT(*) AS n,1.0*COUNT(h.customer_id)/COUNT(*) AS penetration FROM DimCustomer c LEFT JOIN FactHolding h ON c.customer_id=h.customer_id AND h.product='credit_card' GROUP BY income_bracket;
-- Q31 Next-month retention
WITH m AS (SELECT DISTINCT customer_id,d.[month] AS mo FROM FactTransaction t JOIN DimDate d ON d.[date]=t.[date]),g AS (SELECT *,LEAD(mo) OVER(PARTITION BY customer_id ORDER BY mo) AS next_mo FROM m)
SELECT mo,COUNT(*) AS n,SUM(CASE WHEN next_mo=mo+1 THEN 1 ELSE 0 END) AS returned,AVG(CASE WHEN next_mo=mo+1 THEN 1.0 ELSE 0.0 END) AS retention FROM g WHERE mo<12 GROUP BY mo ORDER BY mo;
-- Q32 October without November
SELECT COUNT(DISTINCT a.customer_id) AS absent_nov FROM FactTransaction a WHERE a.[date]>='2023-10-01' AND a.[date]<'2023-11-01' AND NOT EXISTS (SELECT 1 FROM FactTransaction b WHERE b.customer_id=a.customer_id AND b.[date]>='2023-11-01' AND b.[date]<'2023-12-01');
-- Q33 Return after a gap
WITH m AS (SELECT DISTINCT customer_id,d.[month] AS mo FROM FactTransaction t JOIN DimDate d ON d.[date]=t.[date]),g AS (SELECT *,LAG(mo) OVER(PARTITION BY customer_id ORDER BY mo) AS prev_mo FROM m)
SELECT mo,COUNT(*) AS reactivated FROM g WHERE mo>prev_mo+1 GROUP BY mo ORDER BY mo;
-- Q34 First observed cohort
WITH m AS (SELECT DISTINCT customer_id,d.[month] AS mo FROM FactTransaction t JOIN DimDate d ON d.[date]=t.[date]),g AS (SELECT *,MIN(mo) OVER(PARTITION BY customer_id) AS cohort FROM m)
SELECT cohort,mo-cohort AS months_since,COUNT(*) AS n,1.0*COUNT(*)/MAX(COUNT(*)) OVER(PARTITION BY cohort) AS retained FROM g GROUP BY cohort,mo ORDER BY cohort,mo;
-- Q35 Estimated risk
SELECT activity_group,COUNT(*) AS n,AVG(churn_probability) AS avg_risk FROM FactCustomerSnapshot GROUP BY activity_group;
-- Q36 Estimated CLV by segment
SELECT clv_segment,COUNT(*) AS n,AVG(customer_lifetime_value) AS avg_clv FROM FactCustomerSnapshot GROUP BY clv_segment;
-- Q37 Median CLV
WITH g AS (SELECT customer_lifetime_value AS v,ROW_NUMBER() OVER(ORDER BY customer_lifetime_value) AS pos,COUNT(*) OVER() AS n FROM FactCustomerSnapshot)
SELECT AVG(v) AS median_clv FROM g WHERE pos IN ((n+1)/2,(n+2)/2);
-- Q38 Nearest rank p90
WITH g AS (SELECT customer_lifetime_value AS v,CUME_DIST() OVER(ORDER BY customer_lifetime_value) AS pct FROM FactCustomerSnapshot)
SELECT MIN(v) AS p90 FROM g WHERE pct>=0.9;
-- Q39 CLV by channel
SELECT acquisition_channel,COUNT(*) AS n,AVG(customer_lifetime_value) AS avg_clv FROM DimCustomer c JOIN FactCustomerSnapshot s ON s.customer_id=c.customer_id GROUP BY acquisition_channel;
-- Q40 Top quintile of both estimates
WITH g AS (SELECT PERCENT_RANK() OVER(ORDER BY customer_lifetime_value) AS v,PERCENT_RANK() OVER(ORDER BY churn_probability) AS r FROM FactCustomerSnapshot)
SELECT COUNT(*) AS high_both FROM g WHERE v>=0.8 AND r>=0.8;
-- Q41 Ticket coverage
SELECT AVG(CASE WHEN support_tickets_count>0 THEN 1.0 ELSE 0.0 END) AS coverage FROM FactCustomerSnapshot;
-- Q42 Satisfaction
SELECT satisfaction_score,COUNT(*) AS n FROM FactCustomerSnapshot GROUP BY satisfaction_score ORDER BY satisfaction_score;
-- Q43 Mean customer resolution ratio
SELECT AVG(resolved_tickets_ratio) AS avg_resolved FROM FactCustomerSnapshot WHERE support_tickets_count>0;
-- Q44 Recorded topics
SELECT complaint_topics,COUNT(*) AS n FROM FactCustomerSnapshot WHERE complaint_topics IS NOT NULL GROUP BY complaint_topics ORDER BY n DESC;
-- Q45 Ticket count and satisfaction
SELECT support_tickets_count,COUNT(*) AS n,AVG(1.0*satisfaction_score) AS avg_score FROM FactCustomerSnapshot GROUP BY support_tickets_count ORDER BY support_tickets_count;
