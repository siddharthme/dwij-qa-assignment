from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    first_name: str
    last_name: str
    postal_code: str


# Any name and postcode are accepted by the practice store.
TEST_CUSTOMER = Customer(first_name="Test", last_name="Buyer", postal_code="380001")
