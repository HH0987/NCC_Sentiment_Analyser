## The FNSPID news archive, described 2026-12-08

### Original files (Zihan1004/FNSPID)

| File | Size |
|---|---|
| README.md | 0.0 MB |
| Stock_news/All_external.csv | 5.73 GB |
| Stock_news/nasdaq_exteral_data.csv | 23.23 GB |
| Stock_price/full_history.zip | 0.59 GB |

Stock_news/All_external.csv: columns Date, Article_title, Stock_symbol, Url, Publisher, Author, Article, Lsa_summary, Luhn_summary, Textrank_summary, Lexrank_summary. Date examples: 2020-06-05 06:30:54 UTC; 2020-06-03 06:45:20 UTC; 2020-05-26 00:30:07 UTC. Rows with article text in the first 300: 0%.

Stock_news/nasdaq_exteral_data.csv: columns Unnamed: 0, Date, Article_title, Stock_symbol, Url, Publisher, Author, Article, Lsa_summary, Luhn_summary, Textrank_summary, Lexrank_summary. Date examples: 2023-12-16 23:00:00 UTC; 2023-12-12 00:00:00 UTC; 2023-12-12 00:00:00 UTC. Rows with article text in the first 300: 100%.

### Full pass over the headline file (Parquet copy: sabareesh88/FNSPID_external, 13 parts)

Columns: Date, Article_title, Stock_symbol, Url, Publisher, Author, Article, Lsa_summary, Luhn_summary, Textrank_summary, Lexrank_summary
Date examples: 2020-06-05 06:30:54 UTC; 2020-06-03 06:45:20 UTC; 2020-05-26 00:30:07 UTC
Rows: 13,057,514; with a readable date: 13,057,514; unreadable: 0.
Items carrying a time of day: 66% (most common hours, UTC: 09h 8%, 08h 8%, 12h 7%, 10h 7%, 11h 6%).
Repeats of the same ticker, day and headline: 5%. Typical headline length: 60 characters.
Share of rows with a value, by column: Date 100%, Article_title 100%, Stock_symbol 100%, Url 100%, Publisher 100%, Author 100%, Article 100%, Lsa_summary 100%, Luhn_summary 100%, Textrank_summary 100%, Lexrank_summary 100%

| Year | Items | Tickers | S&P members covered | Days with at least one item, per covered member | Share of their trading days |
|---|---|---|---|---|---|
| 1914 | 5 | 1 | 0 | 0 | 0% |
| 1969 | 1 | 1 | 0 | 0 | 0% |
| 1999 | 3,081 | 1 | 0 | 0 | 0% |
| 2000 | 16,176 | 1 | 0 | 0 | 0% |
| 2001 | 21,974 | 1 | 0 | 0 | 0% |
| 2002 | 22,179 | 1 | 0 | 0 | 0% |
| 2003 | 21,557 | 1 | 0 | 0 | 0% |
| 2004 | 24,386 | 1 | 0 | 0 | 0% |
| 2005 | 30,718 | 1 | 0 | 0 | 0% |
| 2006 | 36,057 | 1 | 0 | 0 | 0% |
| 2007 | 464,439 | 1 | 0 | 0 | 0% |
| 2008 | 1,056,009 | 1 | 0 | 0 | 0% |
| 2009 | 960,491 | 2,009 | 410 | 7 | 3% |
| 2010 | 1,200,802 | 3,488 | 495 | 45 | 18% |
| 2011 | 1,571,048 | 4,211 | 529 | 68 | 27% |
| 2012 | 1,569,853 | 4,597 | 538 | 78 | 31% |
| 2013 | 1,192,744 | 4,703 | 553 | 69 | 28% |
| 2014 | 1,166,279 | 5,088 | 568 | 67 | 26% |
| 2015 | 1,364,956 | 5,642 | 572 | 92 | 36% |
| 2016 | 686,338 | 5,502 | 577 | 88 | 35% |
| 2017 | 344,705 | 5,091 | 571 | 83 | 33% |
| 2018 | 523,476 | 5,196 | 574 | 114 | 45% |
| 2019 | 578,683 | 5,175 | 568 | 127 | 50% |
| 2020 | 201,557 | 4,211 | 547 | 63 | 25% |
