import re
import datetime
import pandas as pd
import io

# Category Keyword Mapping for intelligent auto-tagging
CATEGORY_KEYWORDS = {
    "Groceries": ["grocer", "supermarket", "walmart", "food", "safeway", "market", "costco", "aldi", "kroger", "milk", "vegetable"],
    "Eating Out": ["restaurant", "dinner", "lunch", "breakfast", "cafe", "coffee", "starbucks", "mcdonald", "burger", "pizza", "bar", "drink", "pub", "subway", "kfc", "dominos", "bites", "eats"],
    "Utilities & Housing": ["rent", "mortgage", "electricity", "gas", "water", "power", "bill", "internet", "wifi", "phone", "mobile", "landlord", "insurance", "heating"],
    "Subscriptions": ["netflix", "spotify", "hulu", "disney", "prime", "gym", "membership", "icloud", "chatgpt", "youtube", "patreon", "adobe", "saas"],
    "Travel & Transport": ["uber", "lyft", "taxi", "train", "bus", "flight", "airline", "metro", "petrol", "fuel", "parking", "commute", "car", "toll"],
    "Entertainment": ["movie", "cinema", "theater", "game", "ticket", "show", "concert", "club", "fun", "bowling", "museum", "netflix", "arcade"],
    "Shopping": ["amazon", "cloth", "shoe", "dress", "mall", "target", "gift", "gadget", "buy", "bought", "ebay", "walmart", "appliances", "electronics"],
    "Health & Fitness": ["pharmacy", "doctor", "medicine", "hospital", "clinic", "dentist", "health", "insurance", "drug", "pill", "workout", "gym"],
}

def auto_categorize(description: str) -> str:
    """Intelligently map a description to a financial category based on keywords."""
    desc_lower = description.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if re.search(r'\b' + re.escape(keyword) + r'\b', desc_lower) or keyword in desc_lower:
                return category
    return "Others"

def parse_unstructured_text(text: str) -> list:
    """
    Parses unstructured text (like Notepad or Google Notes copy-pastes) line by line.
    Example lines handled:
      - Groceries at Walmart $45.20
      - Uber ride 12
      - 2026-05-20: Coffee 4.50
      - Rent - 1200
      - Bought shoes for 89.99 on Amazon
    """
    expenses = []
    lines = text.strip().split("\n")
    current_year = datetime.datetime.now().year
    
    # Regex to identify date formats (e.g. 2026-05-23, 23/05/2026, 05.23.26, May 23)
    date_pattern = r'\b(\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4})\b'
    # Regex to find numbers that look like prices (e.g. $45.50, 1200, 4.5, -40.00)
    price_pattern = r'(?:\$\s*|\b|[-])(\d+(?:\.\d{1,2})?)\b'

    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # 1. Try to extract date
        date_str = datetime.datetime.now().strftime("%Y-%m-%d")
        date_match = re.search(date_pattern, line)
        cleaned_line = line
        if date_match:
            raw_date = date_match.group(1)
            cleaned_line = cleaned_line.replace(raw_date, "")
            # Try parsing date
            for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d", "%d.%m.%Y", "%m.%d.%y"):
                try:
                    dt = datetime.datetime.strptime(raw_date, fmt)
                    # Correct short year format
                    if dt.year < 100:
                        dt = dt.replace(year=2000 + dt.year)
                    date_str = dt.strftime("%Y-%m-%d")
                    break
                except ValueError:
                    continue
        
        # 2. Extract price
        price_matches = list(re.finditer(price_pattern, cleaned_line))
        if not price_matches:
            continue # No price found on this line, skip it or ignore it
            
        # Usually, the main/last number on the line is the expense amount
        # Let's take the last number as it's typically "spent X" or "rent 1200"
        amount = 0.0
        best_match = None
        
        # Iterate from back to front to find the price
        for match in reversed(price_matches):
            val = float(match.group(1))
            # Ignore numbers that look like years (e.g. 2026) unless they have decimals
            if val == current_year and "." not in match.group(0):
                continue
            amount = val
            best_match = match
            break
            
        if best_match is None:
            # Fallback to first match if all were excluded
            amount = float(price_matches[0].group(1))
            best_match = price_matches[0]
            
        # Remove price match from line to isolate description
        cleaned_line = cleaned_line.replace(best_match.group(0), "")
        
        # Clean up remaining symbols from description
        description = re.sub(r'^\s*[-:=+@*#$]\s*', '', cleaned_line) # Leading bullet points, colons, currency signs
        description = re.sub(r'\s*[-:=+@*#$]\s*$', '', description) # Trailing
        description = re.sub(r'\s+', ' ', description).strip() # Multi-spaces
        
        # Strip common action verbs
        description = re.sub(r'^(spent|paid|bought|cost|purchased|for|on)\s+', '', description, flags=re.IGNORECASE)
        
        if not description:
            description = "Unlabeled Expense"
            
        category = auto_categorize(description)
        
        expenses.append({
            "date": date_str,
            "description": description,
            "amount": amount,
            "category": category
        })
        
    return expenses

def parse_excel_or_csv(file_content: bytes, filename: str) -> list:
    """
    Parses Excel (.xlsx, .xls) or CSV files, mapping column headers automatically.
    """
    try:
        if filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(io.BytesIO(file_content))
        elif filename.endswith('.csv'):
            # Try comma, then semicolon separators
            try:
                df = pd.read_csv(io.BytesIO(file_content))
            except Exception:
                df = pd.read_csv(io.BytesIO(file_content), sep=';')
        else:
            raise ValueError("Unsupported file format")
            
        # Clean columns: lowercase and strip spaces
        df.columns = [str(c).strip().lower() for c in df.columns]
        
        # Find column mappings
        date_col = next((c for c in df.columns if any(k in c for k in ['date', 'time', 'when', 'day'])), None)
        desc_col = next((c for c in df.columns if any(k in c for k in ['desc', 'item', 'particular', 'name', 'detail', 'payee'])), None)
        amount_col = next((c for c in df.columns if any(k in c for k in ['amount', 'spent', 'cost', 'price', 'value', 'charge'])), None)
        category_col = next((c for c in df.columns if any(k in c for k in ['cat', 'type', 'group', 'tag'])), None)
        
        if amount_col is None:
            # Fallback: Find first numeric column that is not a date
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                amount_col = numeric_cols[0]
            else:
                raise ValueError("Could not identify the Amount column in the spreadsheet.")

        expenses = []
        for _, row in df.iterrows():
            # Amount
            try:
                amt = float(row[amount_col])
                if pd.isna(amt) or amt <= 0:
                    continue
            except (ValueError, TypeError):
                continue
                
            # Date
            date_val = datetime.datetime.now().strftime("%Y-%m-%d")
            if date_col is not None and not pd.isna(row[date_col]):
                try:
                    # Let pandas parse the date
                    parsed_date = pd.to_datetime(row[date_col])
                    date_val = parsed_date.strftime("%Y-%m-%d")
                except Exception:
                    # Fallback string regex
                    date_match = re.search(r'\b(\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4})\b', str(row[date_col]))
                    if date_match:
                        date_val = date_match.group(1)
            
            # Description
            desc_val = "Unlabeled Expense"
            if desc_col is not None and not pd.isna(row[desc_col]):
                desc_val = str(row[desc_col]).strip()
                
            # Category
            cat_val = None
            if category_col is not None and not pd.isna(row[category_col]):
                cat_val = str(row[category_col]).strip()
            
            if not cat_val or cat_val.lower() in ['nan', 'none', '']:
                cat_val = auto_categorize(desc_val)
            else:
                # Title case the category for consistency
                cat_val = cat_val.title()
                
            expenses.append({
                "date": date_val,
                "description": desc_val,
                "amount": amt,
                "category": cat_val
            })
            
        return expenses
        
    except Exception as e:
        print(f"Error parsing sheet/csv: {e}")
        raise e
