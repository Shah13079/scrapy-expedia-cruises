# Expedia Cruise Scraper

A sophisticated web scraper built with Scrapy that extracts cruise data from Expedia's API by replicating browser behavior and client-side algorithms.

## Technical Approach

### Client-Side Algorithm Replication
The core innovation of this scraper is the reverse-engineering and Python implementation of Expedia's client-side JavaScript algorithm for generating the `UniqueTId` header. This algorithm:

- Generates a unique identifier per scraping session
- Uses timestamp obfuscation techniques identical to the website's JS functions
- Combines random strings with encoded timestamps to create authentic-looking session IDs
- Mimics the exact behavior of `generateRandomString()`, `getUTCTimeStamp()`, and `setTextContentData()` functions from the original JavaScript

### Browser Mimicry
The scraper implements several techniques to appear as a genuine browser session:

1. **Dynamic Headers Generation**: Headers are built dynamically based on user filters, including:
   - Dynamic referer URLs that reflect the actual search parameters
   - Session-specific UniqueTId generated once per spider run
   - Complete browser headers including User-Agent, sec-ch-ua, and other modern browser identifiers

2. **Stateful Session Management**: 
   - Maintains consistent headers across all requests in a session
   - Uses the same UniqueTId throughout the entire scraping run
   - Preserves filter state between paginated requests

3. **API-Compliant Requests**: 
   - Converts user-friendly filter formats to Expedia's internal API format
   - Handles date conversions between different formats (YYYY-MM-DD to DD-MMM-YYYY)
   - Properly structures JSON payloads matching the API expectations

## Project Structure

```
xpedia/
├── README.md                    # This file
├── scrapy.cfg                   # Scrapy configuration
├── cruise_filters.json          # User-configurable search filters
└── xpedia/
    ├── spiders/
    │   └── expedia_cruise.py   # Main spider implementation
    ├── tid_generator.py        # UniqueTId generation algorithm
    ├── utilities.py            # Helper functions (date/filter conversion, dynamic header building)
    ├── settings.py             # Scrapy settings
    ├── items.py                # Item definitions
    ├── pipelines.py            # Data pipelines
    └── middlewares.py          # Custom middlewares
```

## Features

- **Smart Pagination**: Automatically detects total pages and iterates through all results
- **Flexible Filtering**: Support for multiple filter types:
  - Duration (min/max nights)
  - Departure dates
  - Cruise lines
  - Destination types
- **Price Extraction**: Extracts base fares and total prices (including taxes) for all cabin types
- **Data Export**: Automatically exports to timestamped CSV files

## Installation

1. Clone the repository
2. Install dependencies:
```bash
pip install scrapy
```

## Configuration

Edit `cruise_filters.json` to set your search parameters:

```json
{
  "nights": {
    "min": 3,
    "max": 9
  },
  "departure_dates": {
    "start": "2026-01-01",
    "end": "2026-12-31"
  },
  "destination_type": "All",
  "cruise_lines": {
    "carnival": false,
    "celebrity": true,
    "disney": false,
    "holland_america": false,
    "msc": false,
    "norwegian": false,
    "princess": false,
    "royal_caribbean": false,
    "virgin": false
  }
}
```

## Usage

Run the spider from the project root:

```bash
cd xpedia
scrapy crawl expedia_cruise
```

The scraper will:
1. Generate a unique session ID (UniqueTId)
2. Build dynamic headers based on your filters
3. Query the Expedia API
4. Extract cruise data
5. Export results to a timestamped CSV file

## Output

The scraper exports data with the following columns (all in lowercase convention):
- `voyage_id` - Unique voyage identifier
- `ship_id` - Ship identifier
- `cruise_name` - Name of the cruise
- `sailing_date` - Departure date (YYYY-MM-DD format)
- `duration_nights` - Trip duration in nights
- `itinerary` - Ports of call
- `cruiseline_id` - Cruise line identifier
- `inside_total_price` - Total price for inside cabin
- `inside_base_fare` - Base fare for inside cabin
- `outside_total_price` - Total price for outside cabin
- `outside_base_fare` - Base fare for outside cabin
- `balcony_total_price` - Total price for balcony cabin
- `balcony_base_fare` - Base fare for balcony cabin
- `suite_total_price` - Total price for suite
- `suite_base_fare` - Base fare for suite
- `currency` - Price currency code
- `created_at` - Timestamp of data extraction

## Technical Details

### UniqueTId Generation
The `tid_generator.py` module implements the exact algorithm used by Expedia's client-side JavaScript:
- Generates random alphanumeric strings
- Creates UTC timestamps with millisecond precision
- Applies character-based obfuscation using alternating ASCII offsets
- Combines components in a specific pattern to match the expected format

### Dynamic Header Construction
The `utilities.py` module contains the complete header building logic:
- `build_headers()` function constructs all required headers dynamically
- `build_referer_url()` generates referer URLs that include actual search parameters from filters
- UniqueTId is injected per session for authenticity
- All browser-specific headers (User-Agent, sec-ch-ua, etc.) maintain consistency throughout the session

### Filter Conversion
User-friendly filter formats are converted to API-specific structures:
- Date format conversion (YYYY-MM-DD → DD-MMM-YYYY)
- Cruise line name to ID mapping
- Range-based filters for dates and durations

## Notes

- The scraper respects rate limits through Scrapy's built-in mechanisms
- All prices include taxes (cruise tax is added to base fare)

