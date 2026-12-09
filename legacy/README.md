# Legacy prototypes (2023)

The original scripts from the first version of the project, kept for reference. They are not used by `ncc/` or the research programme and are not maintained.

| File | What it did |
|---|---|
| `reddit_scraper.py`, `authors_most_influential_posts.py` | Ranked Reddit authors by karma and collected their posts |
| `twitter_scraper.py`, `praw_test.py`, `nltk_testing.py` | Early scraping and sentiment experiments |
| `sentiment_scores.py`, `top_level_load.py` | First sentiment scoring and loading |
| `retrieve_historical_data.py`, `retrieve_option_dat.py` | Price and options downloads |
| `csv_to_json.py`, `sdaq_screener_*.csv`, `company_ticker.json` | Ticker list built from a Nasdaq screener export |

The list of Reddit usernames these scripts produced (`candidate_redditors.json`) was removed in December 2026, as it held third-party usernames; the scripts that read it will not run without regenerating it.
