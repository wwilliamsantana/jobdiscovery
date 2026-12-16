import re
import unicodedata


def fold(value: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", value.lower())
                   if not unicodedata.combining(c))


FAMILIES = {
    "data": r"data (?:engineer|scientist|analyst|developer|architect|science)|dados|machine learning|analytics engineer|analista de analytics|business intelligence",
    "project": r"projetos (?:em|de) (?:tecnologia|ti)",
    "security": r"cybersecurity|seguranca da informacao|security engineer",
    "qa": r"qa|quality assurance|test automation|testes",
    "infra": r"devops|sre|cloud engineer|service desk|help desk|suporte tecnico|site reliability|infraestrutura",
    "software": r"developer|desenvolvedor[a]?|software|back[ -]?end|front[ -]?end|full[ -]?stack|tech lead|engenharia de sistemas|programador[a]?|android|ios|mobile engineer|java|python|react|solution architect",
}
LEVELS = {
    "lead": r"lead|lider|principal|staff|manager|gerente",
    "senior": r"senior|sr|especialista",
    "mid": r"pleno|mid",
    "intern": r"estagio|estagiari[oa]|intern|internship",
    "trainee": r"trainee|graduate program",
    "junior": r"junior|jr",
}


def match(title: str, rules: dict[str, str]) -> str:
    for name, pattern in rules.items():
        if re.search(rf"\b(?:{pattern})\b", fold(title)):
            return name
    return "unknown"


def brazil(location: str) -> bool:
    return bool(re.search(r"\b(brasil|brazil|br|sao paulo|campinas|rio de janeiro|curitiba|florianopolis|recife|belo horizonte|fortaleza|porto alegre)\b", fold(location)))
