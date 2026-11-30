# Before it's even saved, all book information is validated here 
def validate_book(book):
    # Checks that the essential information is being provided
    required_fields=[
          "title",
          "authors",
          "category",
          "genre",
          "copies",
          "available",
    ]
