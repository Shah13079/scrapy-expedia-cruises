import random
import string
import datetime
import time

def generate_random_string(length):
    """
    Replicates the JavaScript generateRandomString(e) function.
    Generates a random string of a given length from letters and digits.
    """
    characters = string.ascii_letters + string.digits
    return "".join(random.choice(characters) for _ in range(length))

def get_utc_timestamp(time_diff_minutes=0):
    """
    Replicates the JavaScript getUTCTimeStamp(e) function.
    Gets the current UTC timestamp in milliseconds, offset by a time difference.
    """
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    timestamp_ms = int(now_utc.timestamp() * 1000)
    timestamp_ms += (time_diff_minutes * 60000)
    return timestamp_ms

def set_text_content_data(timestamp):
    """
    Replicates the JavaScript setTextContentData(e) function.
    This is the main obfuscation function for the timestamp.
    """
    timestamp_str = str(timestamp)
    result = []
    
    for index, char in enumerate(timestamp_str):
        digit = int(char)
        char_code = 0
        
        if index % 2 == 0:
            char_code = digit + 66
        else:
            char_code = digit + 67
            
        result.append(chr(char_code))
        
    return "".join(result)

def generate_uniquetid():
    """
    This is the main function that replicates getDesignData()
    to generate the final 'UniqueTId' header.
    """
    timestamp = get_utc_timestamp(time_diff_minutes=0)
    random_str = generate_random_string(5)
    obfuscated_timestamp = set_text_content_data(timestamp)
    
    try:
        uniquetid = (
            random_str +
            obfuscated_timestamp[1] +  
            obfuscated_timestamp +     
            random_str[2] +           
            obfuscated_timestamp[4]    
        )
        return uniquetid
    except IndexError as e:
        print(f"Error generating ID: {e}")
        return None