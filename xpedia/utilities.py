from datetime import datetime
from urllib.parse import urlencode

def convert_date_format(date_str, to_format='%d-%b-%Y'):
    """
    Parses YYYY-MM-DD or DD-MMM-YYYY and returns a formatted string.
    Default output is DD-MMM-YYYY (for the API).
    """
    if not date_str:
        return ""
    try:
        # Try parsing YYYY-MM-DD (from filters)
        dt = datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        try:
            # Try parsing DD-MMM-YYYY (from API)
            dt = datetime.strptime(date_str, '%d-%b-%Y')
        except Exception:
            # Return original string if both fail
            return date_str
    
    # Return in the specified format
    return dt.strftime(to_format)


def convert_filters(user_filters, cruise_line_ids):
    """Convert user-friendly filters to API format"""
    api_filters = []
    
    # Handle nights/duration
    if 'nights' in user_filters and user_filters['nights']:
        if user_filters['nights'].get('min') or user_filters['nights'].get('max'):
            api_filters.append({
                "ranges": [{
                    "from": str(user_filters['nights'].get('min', 1)),
                    "to": str(user_filters['nights'].get('max', 30))
                }],
                "key": "duration"
            })
    
    # Handle destination type
    if 'destination_type' in user_filters and user_filters['destination_type']:
        api_filters.append({
            "key": "destinationType",
            "value": user_filters['destination_type']
        })
    
    # Handle cruise lines
    if 'cruise_lines' in user_filters and user_filters['cruise_lines']:
        selected_lines = []
        for line, selected in user_filters['cruise_lines'].items():
            if selected and line in cruise_line_ids:
                selected_lines.append(cruise_line_ids[line])
        
        if selected_lines:
            api_filters.append({
                "values": selected_lines,
                "key": "cruiselineId"
            })
    
    # Handle departure dates
    if 'departure_dates' in user_filters and user_filters['departure_dates']:
        start_date = user_filters['departure_dates'].get('start', '')
        end_date = user_filters['departure_dates'].get('end', '')
        
        if start_date or end_date:
            api_filters.append({
                "ranges": [{
                    "from": convert_date_format(start_date),
                    "to": convert_date_format(end_date)
                }],
                "key": "departureDateTime"
            })
    
    api_filters.append({})
    
    return {"filters": api_filters}


def build_referer_url(user_filters):
    """
    Builds a dynamic referer URL based on the user's filters.
    """
    base_referer = "https://www.expedia.com/swift/cruise?siid=1207601&referrer=c9cavd58-b8f7-4634-a5ad-26ba9e3c2feb"
    
    params = {
        'destinations': '',
        'startdate': '',
        'enddate': '',
        'minduration': '',
        'maxduration': ''
    }

    if 'departure_dates' in user_filters and user_filters['departure_dates']:
        params['startdate'] = user_filters['departure_dates'].get('start', '')
        params['enddate'] = user_filters['departure_dates'].get('end', '')
        
    if 'nights' in user_filters and user_filters['nights']:
        params['minduration'] = str(user_filters['nights'].get('min', ''))
        params['maxduration'] = str(user_filters['nights'].get('max', ''))
        
    return f"{base_referer}&{urlencode(params)}"

def build_headers(uniquetid, user_filters):
    """
    Builds the complete headers dictionary with dynamic values.
    """
  
    dynamic_referer = build_referer_url(user_filters)
    
  
    return {
        'accept': 'application/json, text/plain, */*',
        'accept-encoding': 'gzip, deflate, br, zstd',
        'accept-language': 'en-GB,en;q=0.9,en-US;q=0.8',
        'cache-control': 'no-cache',
        'content-type': 'application/json',
        'devicetype': 'Desktop',
        'languageid': '1',
        'origin': 'https://www.expedia.com',
        'pragma': 'no-cache',
        'priority': 'u=1, i',
        'referer': dynamic_referer,
        'sec-ch-ua': '"Microsoft Edge";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'siteitemid': '1207601',
        'uniquetid': uniquetid,
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36 Edg/141.0.0.0'
    }
