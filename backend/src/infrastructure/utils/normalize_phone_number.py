import phonenumbers

from src.infrastructure.exceptions import CustomPhoneNumberError


def normalize_phone_number(raw_number: str, region: str = "RU"):
    try:
        parsed = phonenumbers.parse(raw_number, region)
    except phonenumbers.NumberParseException as exc:
        raise CustomPhoneNumberError(raw_number) from exc

    if not phonenumbers.is_valid_number_for_region(parsed, region):
        raise CustomPhoneNumberError(raw_number)

    return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
