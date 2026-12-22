# validate.py

""" Utility Module For Common Validations """

# Imports
import re

# Regular expressions for common validations

## EMail Regex
valid_email = re.compile(r"[\D][\S]*[@][\D][\S]*[\.][\D][\S]*")
valid_phone_number = re.compile(r"\+?1?\-? *\(?\d{3}\)?[- \.]?\d{3}[ -\.]?\d{4}")


# Functions apply the regex string to validate a string

## Validate EMail Addresses
def is_email(text: str) -> bool:
  return bool(valid_email.fullmatch(text))

## Validate American Phone Numbers
def is_phone_num(text: str) -> bool:
  return bool(valid_phone_number.fullmatch(text))
