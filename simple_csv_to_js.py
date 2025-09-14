#!/usr/bin/env python3
"""
Simple script to convert litclock_annotated.csv to JavaScript quotes format.
Matches the exact format specified in the example.
"""

import csv
import re
from collections import defaultdict


def escape_for_js(text):
    """Escape text for JavaScript string literals."""
    # Replace backslashes first to avoid double escaping
    text = text.replace('\\', '\\\\')
    # Replace single quotes
    text = text.replace("'", "\\'")
    # Replace double quotes  
    text = text.replace('"', '\\"')
    # Handle HTML line breaks
    text = text.replace('<br/>', ' ')
    text = text.replace('<br>', ' ')
    return text


def add_time_highlight(quote, time_word):
    """Add <span class='time-highlight'> around the time word in the quote."""
    if not time_word or time_word.lower() in ['unknown', '']:
        return quote
    
    # Use word boundaries for better matching
    pattern = r'\b' + re.escape(time_word) + r'\b'
    
    def replacer(match):
        return f"<span class='time-highlight'>{match.group()}</span>"
    
    return re.sub(pattern, replacer, quote, flags=re.IGNORECASE)


def main():
    input_file = 'litclock_annotated.csv'
    output_file = 'quotes.js'
    
    # Dictionary to store quotes by time
    quotes_by_time = defaultdict(list)
    
    try:
        # Read and process the CSV file
        with open(input_file, 'r', encoding='utf-8') as file:
            reader = csv.reader(file, delimiter='|')
            
            for row in reader:
                if len(row) >= 5:
                    time = row[0].strip()
                    time_word = row[1].strip()
                    quote = row[2].strip()
                    title = row[3].strip() 
                    author = row[4].strip()
                    
                    # Skip if any essential field is empty
                    if not all([time, quote, title, author]):
                        continue
                    
                    # Add time highlighting to the quote
                    highlighted_quote = add_time_highlight(quote, time_word)
                    
                    # Escape everything for JavaScript
                    escaped_quote = escape_for_js(highlighted_quote)
                    escaped_author = escape_for_js(author)
                    escaped_title = escape_for_js(title)
                    
                    # Create the formatted string as shown in the example
                    formatted_quote = f"{escaped_quote}|{escaped_author}|{escaped_title}"
                    
                    quotes_by_time[time].append(formatted_quote)
        
        # Write the JavaScript file
        with open(output_file, 'w', encoding='utf-8') as js_file:
            js_file.write('var quotes = {\n')
            
            # Sort times (00:00, 00:01, etc.)
            sorted_times = sorted(quotes_by_time.keys())
            
            for i, time in enumerate(sorted_times):
                js_file.write(f'            "{time}": [\n')
                
                # Write each quote for this time
                quotes = quotes_by_time[time]
                for j, quote in enumerate(quotes):
                    comma = ',' if j < len(quotes) - 1 else ''
                    js_file.write(f'                "{quote}"{comma}\n')
                
                # Close the time array
                closing = '],' if i < len(sorted_times) - 1 else ']'
                js_file.write(f'            {closing}\n')
            
            js_file.write('        };\n')
        
        print(f"✅ Successfully created {output_file}")
        print(f"📊 Times processed: {len(sorted_times)}")
        total_quotes = sum(len(quotes) for quotes in quotes_by_time.values())
        print(f"📚 Total quotes: {total_quotes}")
        
        # Show some sample output
        print(f"\n📝 Sample times: {sorted_times[:5]}")
        
    except FileNotFoundError:
        print(f"❌ Error: Could not find {input_file}")
        print("Make sure the CSV file is in the same directory as this script.")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
