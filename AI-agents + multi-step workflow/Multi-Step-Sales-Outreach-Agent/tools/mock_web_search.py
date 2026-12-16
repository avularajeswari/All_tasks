
import json


def search_company(name):

    # Read company data from JSON file
    with open("data/company_data.json", "r", encoding="utf-8") as file:
        company_data = json.load(file)

    # Search for company
    result = company_data.get(name)

    if result is None:
        return {
            "error": f"No information found for {name}"
        }

    # Return company information
    return {
        "news": result["news"],
        "products": result["products"],
        "pain_points": result["pain_points"]
    }


# Test the search tool
if __name__ == "__main__":

    result = search_company("Acme")

    print("search_company('Acme') ->")
    print(result)
