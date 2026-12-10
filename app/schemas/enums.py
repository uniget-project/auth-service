from enum import StrEnum


class Role(StrEnum):
    APPLICANT = "applicant"
    MODERATOR = "moderator"
    ADMIN = "admin"


class Degree(StrEnum):
    BACHELOR = "bachelor"
    MASTER = "master"
    DOCTORATE = "doctorate"


class StudyField(StrEnum):
    COMPUTER_SCIENCE = "computer_science"
    ENGINEERING = "engineering"
    ARCHITECTURE = "architecture"
    NATURAL_SCIENCES = "natural_sciences"
    MEDICINE = "medicine"
    AGRICULTURE = "agriculture"
    BUSINESS = "business"
    ECONOMICS = "economics"
    LAW = "law"
    SOCIAL_SCIENCES = "social_sciences"
    HUMANITIES = "humanities"
    EDUCATION = "education"
    ARTS = "arts"
    MEDIA = "media"
    HOSPITALITY = "hospitality"


class Currency(StrEnum):
    KZT = "KZT"
    RUB = "RUB"
    KGS = "KGS"
    UZS = "UZS"
    BYN = "BYN"
    USD = "USD"
    EUR = "EUR"


class Exam(StrEnum):
    UNT = "unt"
    EGE = "ege"
    ORT = "ort"
    CT = "ct"
    DTM = "dtm"
    INTERNAL = "internal"
    IELTS = "ielts"
    TOEFL = "toefl"
    DUOLINGO = "duolingo"
    SAT = "sat"
    ACT = "act"
    GRE = "gre"
    GMAT = "gmat"


class Subject(StrEnum):
    MATH = "math"
    MATH_LITERACY = "math_literacy"
    READING_LITERACY = "reading_literacy"
    KAZAKHSTAN_HISTORY = "kazakhstan_history"
    WORLD_HISTORY = "world_history"
    HISTORY = "history"
    RUSSIAN = "russian"
    KAZAKH = "kazakh"
    ENGLISH = "english"
    FOREIGN_LANGUAGE = "foreign_language"
    LITERATURE = "literature"
    PHYSICS = "physics"
    CHEMISTRY = "chemistry"
    BIOLOGY = "biology"
    GEOGRAPHY = "geography"
    INFORMATICS = "informatics"
    SOCIAL_STUDIES = "social_studies"
    LAW = "law"
    CREATIVE = "creative"
