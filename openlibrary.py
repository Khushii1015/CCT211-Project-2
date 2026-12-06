import urllib.request 
import urllib.parse 
import json

def search_books(search_field, search_text):
    if search_text.strip() == "":
       return[]
    search_text = urllib.parse.quote_plus(search_text)

    url = "https://openlibrary.org/search.json"
    url = url + "?" + search_field + "=" + search_text

    try:
         with urllib.request.urlopen(url, timeout=10) as response:
             data = json.load(response)

         return data["docs"]
    except OSError:
        raise
def get_book_details(book):
   details = {
      "title": book.get("title", ""),
      "authors": book.get("author_name", []),
      "author_ids": book.get("author_key", []),
      "year": book.get("first_publish_year", None),
      "cover_id": book.get("cover_i", None),
      "book_id": book.get("key", "")
   }
   return details 

def get_cover_url(cover_id):
    if cover_id is None:
        return ""
    url = "https://covers.openlibrary.org/b/id/"
    url = url + str(cover_id) + "-M.jpg"

    return url
