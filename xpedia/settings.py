# Scrapy settings for xpedia project

BOT_NAME = "xpedia"

SPIDER_MODULES = ["xpedia.spiders"]
NEWSPIDER_MODULE = "xpedia.spiders"

# Obey robots.txt rules
ROBOTSTXT_OBEY = False

COOKIES_ENABLED = True

# Set settings whose default value is deprecated to a future-proof value
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"
