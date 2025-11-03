import os
import math
import json
import scrapy
from datetime import datetime
from xpedia.tid_generator import generate_uniquetid
from xpedia.utilities import convert_date_format, convert_filters, build_headers
from urllib.parse import urlencode

class ExpediaCruiseSpider(scrapy.Spider):
    name = 'expedia_cruise'
    
    custom_settings = {
        'FEEDS': {
            f"cruises_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv": {
                'format': 'csv',
                'encoding': 'utf8',
                'store_empty': False,
                'overwrite': True,
            }
        }
    }

    # Cruise line ID mapping
    CRUISE_LINE_IDS = {
        'carnival': '1',
        'celebrity': '2', 
        'disney': '3',
        'holland_america': '4',
        'msc': '5',
        'norwegian': '6',
        'princess': '7',
        'royal_caribbean': '8',
        'virgin': '9'
    }

    base_url = 'https://www.expedia.com/nitroapi/v2/cruise?&sortColumn=price&sortOrder=asc&includeFacets=hasAgGroupRate&includeFacets=uniqueId&pageSize=9&groupByItineraryId=true&applyExchangeRates=true&ignoreCruiseTaxInclusivePref=true&requestSource=1'
    
    def __init__(self, *args, **kwargs):
        super(ExpediaCruiseSpider, self).__init__(*args, **kwargs)
        self.logger.info("Generating UniqueTId for this spider run...")
        self.uniquetid = generate_uniquetid()
        self.payload = {}
        self.headers = {}


    def start_requests(self):
        filters_file = 'cruise_filters.json'

        if not os.path.exists(filters_file):
            self.logger.error(f"Filters file '{filters_file}' not found in project root!")
            return
        # Load filters from file
        with open(filters_file, 'r') as f:
            user_filters = json.load(f)
        # Convert to API format
        self.payload = convert_filters(user_filters, self.CRUISE_LINE_IDS)
        self.headers = build_headers(self.uniquetid, user_filters)

        page_1_url = self.base_url + "&pageStart=1&fetchFacets=true"
        
        yield scrapy.Request(
            url= page_1_url,
            method= 'POST',
            headers= self.headers,
            body= json.dumps(self.payload),
            callback= self.parse,
            meta={'page_num': 1}
        )
    
    def parse(self, response):
        current_page = response.meta.get('page_num', 1)
        self.logger.info(f"--- Processing Page {current_page} ---")

        try:
            data = response.json()
            response_data = data.get('data', {})
        except json.JSONDecodeError:
            self.logger.error(f"Failed to decode JSON from {response.url}")
            return
        
        cruise_listings = response_data.get('list', [])
        
        for item in cruise_listings:
            cruise_name = item.get('cruiseTourName') or item.get('name')
            ship_id = item.get('ship', {}).get('id') 
            cruiseline_id = item.get('ship', {}).get('cruiseline', {}).get('id')
            itinerary_ports = item.get('itinerary', {}).get('portsOfCalls')
            duration = item.get('itinerary', {}).get('duration')

            for package in item.get('packages', []):
                sailing_date = package.get('startDateTime')
                price_items = package.get('prices', [{}])[0].get('items', [])
                cruise_tax = 0.0
                for price_item in price_items:
                    if price_item.get('code') == 'CruiseTax':
                        cruise_tax = price_item.get('value', 0.0)
                        break
                
                calculated_prices = {}
                for price_item in price_items:
                    room_name = price_item.get('name')
                    if room_name in ["Inside", "Outside", "Balcony", "Suite"]:
                        base_fare = price_item.get('value', 0.0)
                        total_price = base_fare + cruise_tax
                        final_price = int(total_price)

                        calculated_prices[room_name] = {
                            'base_fare': base_fare,
                            'total_price': final_price,
                            'currency': package.get('prices', [{}])[0].get('currencyCode')
                        }

                clean_date = sailing_date.split('T')[0] if sailing_date else ''
                # Create a base item with all the common info
                base_item = {
                    'voyage_id': package.get('voyageId'),
                    'ship_id': ship_id,
                    'cruise_name': cruise_name,
                    'sailing_date': convert_date_format(clean_date, to_format='%Y-%m-%d'),
                    'duration_nights': duration,
                    'itinerary': itinerary_ports,
                   
                    'cruiseline_id': cruiseline_id,
                    
                }
                
                # Add the flattened prices to the base item
                for room_name, price_data in calculated_prices.items():
                    base_item[f'{room_name.lower()}_total_price'] = price_data['total_price']
                    base_item[f'{room_name.lower()}_base_fare'] = price_data['base_fare']
                
                # Add a single currency field if it exists
                if calculated_prices:
                    # Get currency from the first item in calculated_prices
                    first_room_currency = next(iter(calculated_prices.values())).get('currency')
                    base_item['currency'] = first_room_currency

                base_item['created_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                yield base_item
        
       
        # We only run this logic on the *first* page response
        if current_page == 1:
            total_items = response_data.get('total')
            page_size = response_data.get('pageSize')

            if total_items and page_size:
                total_pages = math.ceil(total_items / page_size)
                self.logger.info(f"Total items: {total_items}, Page size: {page_size}, Total pages: {total_pages}")
                
                for page in range(2, total_pages + 1):
                    next_page_url = self.base_url + f"&pageStart={page}&fetchFacets=false"
                    
                    yield scrapy.Request(
                        url=next_page_url,
                        method='POST',
                        headers=self.headers,
                        body=json.dumps(self.payload), 
                        callback=self.parse,
                        meta={'page_num': page} 
                    )
           