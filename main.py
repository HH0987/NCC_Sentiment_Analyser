"""Command-line entry point for the NCC Sentiment Analyser.

Examples:
    python main.py --tickers AAPL MSFT NVDA --start 2023-01-01
    python main.py --tickers TSLA --start 2024-01-01 --reddit
    python main.py --tickers AAPL --start 2023-01-01 --model logistic
"""
import argparse

from ncc.pipeline import run_pipeline


def main():
    p = argparse.ArgumentParser(description="Predict next-day price direction from sentiment + price features.")
    p.add_argument("--tickers", nargs="+", required=True, help="Ticker symbols, e.g. AAPL MSFT")
    p.add_argument("--start", required=True, help="Start date YYYY-MM-DD")
    p.add_argument("--end", default=None, help="End date YYYY-MM-DD (default: today)")
    p.add_argument("--model", default="forest", choices=["forest", "logistic"])
    p.add_argument("--reddit", action="store_true", help="Also scrape Reddit (needs API creds in .env)")
    p.add_argument("--no-news", action="store_true", help="Skip news RSS")
    args = p.parse_args()

    table, report = run_pipeline(
        tickers=args.tickers,
        start=args.start,
        end=args.end,
        use_news=not args.no_news,
        use_reddit=args.reddit,
        model_kind=args.model,
    )

    print("\n" + "=" * 52)
    if report is None:
        print("Not enough data to train yet — collect more history and re-run.")
    else:
        print(report.summary())
        if report.feature_importance:
            print("\nTop features:")
            for name, imp in list(report.feature_importance.items())[:5]:
                print(f"  {name:16s} {imp:.3f}")
    print("=" * 52)


if __name__ == "__main__":
    main()
