import trafilatura

def parse_page(html):

    result = trafilatura.extract(
        html,
        output_format="json",
        with_metadata=True,
        include_comments=False,
        include_tables=True
    )

    if not result:
        return None

    return result

