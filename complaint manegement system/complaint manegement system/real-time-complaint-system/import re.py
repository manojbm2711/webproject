import re
# Sample text
text = "Contact me at john.doe@example.com or call me at 123-456-7890. Visit
https://www.example.com for more info."
# Regex patterns
email_pattern = r'\S+@\S+\.\S+'
phone_pattern = r'\d{3}-\d{3}-\d{4}'
url_pattern = r'https?://[^\s]+'
# Find email
email = re.findall(email_pattern, text)
print("Email found:", email)
# Find phone number
phone = re.findall(phone_pattern, text)
print("Phone number found:", phone)
# Find URL
url = re.findall(url_pattern, text)
print("URL found:", url)