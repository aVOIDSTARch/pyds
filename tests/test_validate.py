# test_validate.py

# Imports
from pyds.utils.validate import is_email, is_phone_num


# Test Validating Emails
def test_is_email() -> None:
  assert is_email("email@email.com")
  assert not is_email("9email@email.com")
  assert not is_email("email#email.com")
  assert not is_email("email@emailcom")
  assert not is_email("@email.com")
  assert not is_email("email@2email.com")
  assert not is_email("email@email.")
  assert not is_email("email@email.2com")

# Test Validate American Phone Number
def test_is_phone_num() -> None:
  assert is_phone_num("+1 (800)-555-1212")
  assert is_phone_num("+1-(800)-555-1212")
  assert is_phone_num("1-(800)-555-1212")
  assert is_phone_num("+1(800)-555-1212")
  assert is_phone_num("1 (800)-555-1212")
  assert is_phone_num("+(800)-555-1212")
  assert is_phone_num("+ (800)-555-1212")
  assert is_phone_num("+1 800)-555-1212")
  assert is_phone_num("+1 (800-555-1212")
  assert is_phone_num("+1 800-555-1212")
  assert is_phone_num("+1 (800)-555-1212")
  assert is_phone_num("(800)-555-1212")
  assert is_phone_num(" (800)-555-1212")
  assert is_phone_num("1(800)-555-1212")
  assert is_phone_num("800-555-1212")
  assert is_phone_num(" 800-555-1212")
  assert is_phone_num("1 800-555-1212")
  assert is_phone_num("1-800-555-1212")
  assert is_phone_num("800.555.1212")
  assert is_phone_num("800 555 1212")
  assert is_phone_num("8005551212")
  assert not is_phone_num("+1 (80)-555-1212")
  assert not is_phone_num("+1 (800)-55-1212")
  assert not is_phone_num("+1 (800)-555-121")
  assert not is_phone_num("+1 (8000)-555-1212")
  assert not is_phone_num("+1 (800)-5555-1212")
  assert not is_phone_num("+1 (800)-555-12122")
  assert not is_phone_num("+1 (800)_555-1212")
  assert not is_phone_num("+1 (800)-555_1212")
