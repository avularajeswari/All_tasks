
import asyncio

async def mock_web_search(company_name):
    """Simulate a web search for a company."""

    await asyncio.sleep(1)

    # Intentionally simulate one company with no search result
    if company_name == "NoResult Company":
        return None

    return {
        "company": company_name,
        "notes": (
            f"{company_name} is a sample company. "
            f"Research indicates it operates in its respective industry. "
            f"Further business details can be verified through official sources."
        ),
        "source": f"https://example.com/{company_name.lower().replace(' ', '-')}"
    }
