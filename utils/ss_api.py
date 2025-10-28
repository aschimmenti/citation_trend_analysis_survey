import requests
import time

BASE_URL = "https://api.semanticscholar.org/graph/v1"

def get_abstract_from_title(title):
    search_url = f"{BASE_URL}/paper/search"
    params = {
        "query": title,
        "limit": 1,  # return top result
        "fields": "title,abstract,url"
    }
    response = requests.get(search_url, params=params)
    data = response.json()

    if 'data' in data and len(data['data']) > 0:
        paper = data['data'][0]
        return paper.get('abstract', None), paper.get('url', None)
    return None, None

# Example usage
title = "Editorial: Neuro-Symbolic AI and the Semantic Web"
abstract, url = get_abstract_from_title(title)
print("Abstract:", abstract)
print("URL:", url)
