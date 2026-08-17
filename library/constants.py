from enum import StrEnum

class BookCategory(StrEnum): # Classe de choices para o modelo Book
    FICTION = "fiction"
    FANTASY = "fantasy"
    SCIENCE_FICTION = "science_fiction"
    ROMANCE = "romance"
    HORROR = "horror"
    MYSTERY = "mystery"
    THRILLER = "thriller"
    ADVENTURE = "adventure"
    DRAMA = "drama"
    COMEDY = "comedy"
    BIOGRAPHY = "biography"
    AUTOBIOGRAPHY = "autobiography"
    HISTORY = "history"
    SCIENCE = "science"
    TECHNOLOGY = "technology"
    PHILOSOPHY = "philosophy"
    PSYCHOLOGY = "psychology"
    SELF_HELP = "self_help"
    EDUCATION = "education"
    BUSINESS = "business"
    FINANCE = "finance"
    POLITICS = "politics"
    RELIGION = "religion"
    POETRY = "poetry"
    CLASSICS = "classics"
    CHILDREN = "children"
    YOUNG_ADULT = "young_adult"
    COOKING = "cooking"
    TRAVEL = "travel"
    ART = "art"
    HEALTH = "health"

    @classmethod
    def choices(cls):
        return [(category.value, category.name.title().replace("_"," "))for category in cls]