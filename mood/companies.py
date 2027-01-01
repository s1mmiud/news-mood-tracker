"""The companies tracked: NSE symbol, display name, search phrase and how headlines name them."""

# Headlines that match a name but are about something else: the TCS tax, sponsored races and US filings.
EXCLUDE = r"(?i)marathon|\bTDS\b|tax collect|\bTCS (?:rate|on foreign|credit|non-compliance|letter)|\bLRS\b|FEMA|chess"

COMPANIES = {
    "RELIANCE": ("Reliance Industries", '"Reliance Industries"', r"\bReliance Industries\b|\bRIL\b"),
    "TCS": ("TCS", '"TCS"', r"\bTCS\b|Tata Consultancy"),
    "HDFCBANK": ("HDFC Bank", '"HDFC Bank"', r"\bHDFC Bank\b"),
    "INFY": ("Infosys", '"Infosys"', r"\bInfosys\b"),
    "ICICIBANK": ("ICICI Bank", '"ICICI Bank"', r"\bICICI Bank\b"),
    "SBIN": ("State Bank of India", '"State Bank of India" OR "SBI"', r"\bSBI\b(?! (?:Life|Cards?|Mutual|Funds?|Securities|General))|State Bank of India"),
    "BHARTIARTL": ("Bharti Airtel", '"Airtel"', r"\bAirtel\b(?! Africa)"),
    "ITC": ("ITC", '"ITC Ltd" OR "ITC share"', r"\bITC\b(?! Hotels?)"),
    "LT": ("Larsen & Toubro", '"Larsen & Toubro" OR "L&T"', r"\bL&T\b(?! (?:Finance|Technology|Tech))|Larsen (?:&|and) Toubro"),
    "HINDUNILVR": ("Hindustan Unilever", '"Hindustan Unilever" OR "HUL"', r"\bHUL\b|Hindustan Unilever"),
    "BAJFINANCE": ("Bajaj Finance", '"Bajaj Finance"', r"\bBajaj Finance\b"),
    "MARUTI": ("Maruti Suzuki", '"Maruti Suzuki"', r"\bMaruti\b"),
    "SUNPHARMA": ("Sun Pharma", '"Sun Pharma"', r"\bSun Pharma"),
    "TATASTEEL": ("Tata Steel", '"Tata Steel"', r"\bTata Steel\b(?! Chess)"),
    "WIPRO": ("Wipro", '"Wipro"', r"\bWipro\b"),
    "AXISBANK": ("Axis Bank", '"Axis Bank"', r"\bAxis Bank\b"),
    "KOTAKBANK": ("Kotak Mahindra Bank", '"Kotak Mahindra Bank" OR "Kotak Bank"', r"\bKotak (?:Mahindra )?Bank\b"),
    "ADANIENT": ("Adani Enterprises", '"Adani Enterprises"', r"\bAdani Enterprises\b|\bAdani Ent\b"),
    "ASIANPAINT": ("Asian Paints", '"Asian Paints"', r"\bAsian Paints?\b"),
    "TITAN": ("Titan", '"Titan Company" OR "Titan share"', r"\bTitan (?:Company|shares?|stock|Q[1-4])\b"),
}
