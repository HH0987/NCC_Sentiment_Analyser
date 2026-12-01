import tweepy
from ncc.config import twitter_credentials

# Get your Twitter API credentials from https://developer.twitter.com/en/apps
sec_dict = twitter_credentials()
CONSUMER_KEY = sec_dict['API_KEY']
CONSUMER_SECRET = sec_dict['API_SECRET']
ACCESS_TOKEN = sec_dict['ACCESS_TOKEN']
ACCESS_TOKEN_SECRET = sec_dict['ACCESS_SECRET']

# Create a Tweepy API object
auth = tweepy.OAuthHandler(CONSUMER_KEY, CONSUMER_SECRET)
auth.set_access_token(ACCESS_TOKEN, ACCESS_TOKEN_SECRET)
api = tweepy.API(auth)

# Search for tweets that mention stocks and were written by Elon Musk
tweets = api.search_tweets(q="stocks -filter:retweets -filter:links -filter:replies from:elonmusk", count=1)

# Print the tweets
for tweet in tweets:
  print(tweet.text)
