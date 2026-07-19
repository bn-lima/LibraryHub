from enum import StrEnum

class AccountRole(StrEnum):
    EMPLOYEE = "Employee"
    CLIENT = "Client"
    
    @classmethod
    def choices(cls):
        return [(category.value, category.name.title()) for category in cls]