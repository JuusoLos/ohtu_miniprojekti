def generate_bibtex(citations: list) -> str:
    bibtex = ""
    for citation in citations:
        citation = citation.to_dict()
        bibtex += f"@{citation['type']}{{{citation['citation_key']},\n"
        for field, value in citation.items():
            if field not in ['id', 'citation_key', 'type']:
                if value is not None and value != "":
                    bibtex += f"  {field} = {{{value}}},\n"
        bibtex += "}\n\n"
    bibtex = bibtex[:-2]
    return bibtex