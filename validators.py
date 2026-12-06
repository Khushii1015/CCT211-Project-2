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

    for field in required_fields:
        if field not in book or book[field] is None:
            raise ValueError(field.replace("_", " ").title() + " is required.")

    # Checking the title of the book
    if not str(book["title"]).strip():
        raise ValueError("Book title cannot be empty.")

    # Checking the authors
    if not isinstance(book["authors"], list) or len(book["authors"])==0:
        raise ValueError("At least one author is required.")
    clean_authors=[]
    for author in book["authors"]:
        if not isinstance(author, dict):
            raise ValueError("Author information must be provided correctly.")

        name=str(author.get("name")or"").strip()

        if not name:
            raise ValueError("Every author must have a name.")

        ol_key=author.get("ol_key")
        if ol_key:
            ol_key=str(ol_key).strip()

        clean_authors.append({
            "ol_key": ol_key,
            "name": name
        })

    # Checking the book subjects
    subjects=book.get("subjects", [])
    if not isinstance(subjects, list):
        raise ValueError("Subjects must be provided as a list.")

    clean_subjects=[]

    for subject in subjects:
        subject=str(subject).strip()
        if subject and subject not in clean_subjects:
            clean_subjects.append(subject)

    # Checking based on the genre and category
    category=str(book["category"]).strip()
    genre=str(book["genre"]).strip()

    if not category:
        raise ValueError("Category cannot be empty.")
    if not genre:
        raise ValueError("Genre cannot be empty.")

    # Checking the number of book copies
    try:
        copies=int(book["copies"])
        available=int(book["available"])
    except (ValueError, TypeError):
        raise ValueError("Copies and availability must be whole numbers.")

    if copies<1:
        raise ValueError("Copies must be at least 1.")
    if available<0 or available>copies:
        raise ValueError("Available copies must be between 0 and total copies.")
        
    # Checking the book publication year
    year=book.get("year")
    if year=="":
        year=None
    if year is not None:
        try:
            year=int(year)
        except (ValueError, TypeError):
            raise ValueError("Publication year must be a whole number.")
        if year<1:
            raise ValueError("Publication year must be a positive number.")
            
    # Checking the ISBN of the book(s)
    isbn=str(book.get("isbn") or"").strip()
    if isbn=="":
        isbn=None

    # Checking the Open Library work key
    ol_work_key=str(book.get("ol_work_key") or"").strip()
    if ol_work_key=="":
        ol_work_key=None

    # Checking the cover ID of the book
    cover_id=book.get("cover_id")
    if cover_id=="":
        cover_id=None

    if cover_id is not None:
        try:
            cover_id=int(cover_id)
        except (ValueError, TypeError):
            raise ValueError("Cover ID must be a whole number.")

    # Returning the cleaned book information
    clean_book={
        "id": book.get("id"),
        "ol_work_key": ol_work_key,
        "isbn": isbn,
        "title": str(book["title"]).strip(),
        "year": year,
        "authors": clean_authors,
        "subjects": clean_subjects,
        "cover_id": cover_id,
        "category": category,
        "genre": genre,
        "copies": copies,
        "available": available,
    }
    return clean_book
    
# Checking to ensure whether book information has been updated
def validate_book_update(copies, available, category, genre):
    # Examining the number of copies for the book(s)
    try:
        copies=int(copies)
        available=int(available)
    except (ValueError, TypeError):
        raise ValueError("Copies and availablity must be whole numbers.")

    if copies<1:
        raise ValueError("Copies must be at least 1.")
    if available<0 or available>copies:
        raise ValueError("Available copies must be between 0 and total copies.")

    # Checking the book category and genre
    category=str(category or "").strip()
    genre=str(genre or "").strip()
    if not category:
        raise ValueError("Category cannot be empty.")
    if not genre:
        raise ValueError("Genre cannot be empty.")

    return copies, available, category, genre

   













