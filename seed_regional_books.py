import sys
import random
import urllib.parse
from app import create_app
from app.extensions import db
from app.models.book import Book, Author, Category, Language
from app.models.member import Member, Role

app = create_app()
app.app_context().push()

# Admin user
admin_role = Role.query.filter_by(name='Admin').first()
admin_user = Member.query.filter_by(role_id=admin_role.id).first() if admin_role else None
admin_id = admin_user.id if admin_user else None

# Categories cache
cat_names = ['Fiction', 'Non-Fiction', 'Biography', 'History', 'Romance', 'Thriller', 'Mystery', 'Poetry', 'Philosophy', 'Classic']
cats = {}
for name in cat_names:
    cat = Category.query.filter_by(name=name).first()
    if not cat:
        cat = Category(name=name)
        db.session.add(cat)
        db.session.flush()
    cats[name] = cat.id

# Language cache
lang_codes = ['hi', 'ta', 'te']
langs = {}
for code in lang_codes:
    lang = Language.query.filter_by(code=code).first()
    if lang:
        langs[code] = lang.id

# We need 50 books per language. We'll generate realistic-looking famous book lists.

hindi_books = [
    ("Godan", "Munshi Premchand", "Fiction", 1936),
    ("Gaban", "Munshi Premchand", "Fiction", 1931),
    ("Rashmirathi", "Ramdhari Singh Dinkar", "Poetry", 1952),
    ("Madhushala", "Harivansh Rai Bachchan", "Poetry", 1935),
    ("Tamas", "Bhisham Sahni", "History", 1974),
    ("Gunahon Ka Devta", "Dharamvir Bharati", "Romance", 1949),
    ("Chitralekha", "Bhagwati Charan Verma", "Philosophy", 1934),
    ("Raag Darbari", "Shrilal Shukla", "Fiction", 1968),
    ("Maila Anchal", "Phanishwar Nath Renu", "Fiction", 1954),
    ("Kamayani", "Jaishankar Prasad", "Poetry", 1936),
    ("Aapka Bunti", "Mannu Bhandari", "Fiction", 1971),
    ("Nirmala", "Munshi Premchand", "Fiction", 1927),
    ("Yama", "Mahadevi Varma", "Poetry", 1936),
    ("Chandrakanta", "Devaki Nandan Khatri", "Fantasy", 1888), # Using Fantasy/Thriller category logic fallback
    ("Kitne Pakistan", "Kamleshwar", "History", 2000),
    ("Volga Se Ganga", "Rahul Sankrityayan", "History", 1943),
    ("Kashi Ka Assi", "Kashinath Singh", "Fiction", 2004),
    ("Tyaagpatra", "Jainendra Kumar", "Fiction", 1937),
    ("Urvashi", "Ramdhari Singh Dinkar", "Poetry", 1961),
    ("Aashadh Ka Ek Din", "Mohan Rakesh", "Classic", 1958),
    ("Saket", "Maithili Sharan Gupt", "Poetry", 1931),
    ("Kurukshetra", "Ramdhari Singh Dinkar", "Poetry", 1946),
    ("Pinjar", "Amrita Pritam", "Fiction", 1950),
    ("Pachpan Khambe Laal Deewarein", "Usha Priyamvada", "Fiction", 1961),
    ("Trikon", "Agyeya", "Poetry", 1950),
    (" शेखर: एक जीवनी", "Agyeya", "Biography", 1940),
    ("Baanbhatt ki Aatmkatha", "Hazari Prasad Dwivedi", "Biography", 1946),
    ("Mrignayani", "Vrindavan Lal Verma", "History", 1950),
    ("Karmabhoomi", "Munshi Premchand", "Fiction", 1932),
    ("Rangbhoomi", "Munshi Premchand", "Fiction", 1924),
    ("Sevasadan", "Munshi Premchand", "Fiction", 1919),
    ("Jhansi Ki Rani", "Subhadra Kumari Chauhan", "Poetry", 1930),
    ("Andha Yug", "Dharamvir Bharati", "Classic", 1953),
    ("Idgah", "Munshi Premchand", "Fiction", 1933),
    ("Mansarovar", "Munshi Premchand", "Fiction", 1936),
    ("Pus Ki Raat", "Munshi Premchand", "Fiction", 1930),
    ("Kafan", "Munshi Premchand", "Fiction", 1936),
    ("Mera Bachpan", "Harivansh Rai Bachchan", "Biography", 1969),
    ("Pehla Girmitiya", "Giriraj Kishore", "History", 1999),
    ("Aadhe Adhure", "Mohan Rakesh", "Classic", 1969),
    ("Jhutha Sach", "Yashpal", "Fiction", 1958),
    ("Divya", "Yashpal", "Fiction", 1945),
    ("Tritiya Panthi", "Chitra Mudgal", "Fiction", 2000),
    ("Awaaz", "Suryakant Tripathi 'Nirala'", "Poetry", 1930),
    ("Parimal", "Suryakant Tripathi 'Nirala'", "Poetry", 1930),
    ("Anamika", "Suryakant Tripathi 'Nirala'", "Poetry", 1923),
    ("Gitanjali (Hindi Trans.)", "Rabindranath Tagore", "Poetry", 1910),
    ("Mitti Ki Barat", "Shivmangal Singh Suman", "Poetry", 1974),
    ("Niti Shatak", "Bhartrihari", "Philosophy", 600),
    ("Madhushala 2", "Harivansh Rai Bachchan", "Poetry", 1936)
]

tamil_books = [
    ("Ponniyin Selvan", "Kalki Krishnamurthy", "History", 1954),
    ("Thirukkural", "Thiruvalluvar", "Philosophy", 0),
    ("Sivagamiyin Sabatham", "Kalki Krishnamurthy", "History", 1944),
    ("Parthiban Kanavu", "Kalki Krishnamurthy", "History", 1943),
    ("Velpari", "Su. Venkatesan", "History", 2018),
    ("Kaval Kottam", "Su. Venkatesan", "History", 2008),
    ("Vanthiyathevan Vaal", "Kalki Krishnamurthy", "History", 1955),
    ("Oru Oorile Oru Rajakumari", "Sujatha", "Fiction", 1990),
    ("Karikkattu Ithihasam", "Vairamuthu", "Fiction", 2001),
    ("Kallikkattu Ithihasam", "Vairamuthu", "Fiction", 2001),
    ("En Iniya Iyanthira", "Sujatha", "Thriller", 1980),
    ("Meendum Jeeno", "Sujatha", "Thriller", 1987),
    ("Niramatra Vaanavil", "Sujatha", "Fiction", 1990),
    ("Sila Nerangalil Sila Manithargal", "Jayakanthan", "Fiction", 1970),
    ("Oru Nadigai Natakam Paarkiral", "Jayakanthan", "Fiction", 1971),
    ("Yugasandhi", "Jayakanthan", "Fiction", 1963),
    ("Karisal", "Ki. Rajanarayanan", "Fiction", 1980),
    ("Gopallapuram", "Ki. Rajanarayanan", "Fiction", 1990),
    ("Puyalile Oru Thoni", "P. Singaram", "Fiction", 1972),
    ("J.J. Sila Kurippugal", "Sundara Ramaswamy", "Fiction", 1981),
    ("Oru Puliyamarathin Kathai", "Sundara Ramaswamy", "Fiction", 1966),
    ("Mogamul", "T. Janakiraman", "Romance", 1961),
    ("Amma Vandhaal", "T. Janakiraman", "Fiction", 1966),
    ("Udaiyar", "Balakumaran", "History", 2000),
    ("Irumbu Kuthirai", "Balakumaran", "Fiction", 1984),
    ("Vesham", "Sivashankari", "Fiction", 1990),
    ("Kurinji Malar", "Na. Parthasarathy", "Romance", 1965),
    ("Aram", "Jeyamohan", "Fiction", 2011),
    ("Vellai Yaanai", "Jeyamohan", "Fiction", 2013),
    ("Venmurasu", "Jeyamohan", "Classic", 2014),
    ("Thanneer", "Ashokamitran", "Fiction", 1973),
    ("Pathinettavathu Atchakkodu", "Ashokamitran", "Fiction", 1977),
    ("Kuruthipunal", "Indira Parthasarathy", "Fiction", 1975),
    ("Sarithira Nayagi", "Sandilyan", "History", 1980),
    ("Yavana Rani", "Sandilyan", "History", 1960),
    ("Kadal Pura", "Sandilyan", "History", 1967),
    ("Manjal Veyil", "Indumathi", "Romance", 1985),
    ("Tharai Iirangum Vimanangal", "Indumathi", "Fiction", 1980),
    ("Cheraman Kadhali", "Kannadasan", "History", 1980),
    ("Arthamulla Indhumatham", "Kannadasan", "Philosophy", 1970),
    ("Kutram Kadithal", "Pramil", "Poetry", 1990),
    ("Vaalmiki", "S. Ramakrishnan", "Fiction", 2005),
    ("Sancharam", "S. Ramakrishnan", "Fiction", 2014),
    ("Yaamam", "S. Ramakrishnan", "Fiction", 2007),
    ("Madhorubhagan", "Perumal Murugan", "Fiction", 2010),
    ("Poonachi", "Perumal Murugan", "Fiction", 2016),
    ("Koolamadari", "Perumal Murugan", "Fiction", 2000),
    ("Aalanda Patchi", "Perumal Murugan", "Fiction", 2012),
    ("Keezhadi", "Amarnath", "History", 2019),
    ("Nizhal Mutram", "Perumal Murugan", "Fiction", 1993)
]

telugu_books = [
    ("Maha Prasthanam", "Sri Sri", "Poetry", 1950),
    ("Amaravati Kathalu", "Satyam Sankaramanchi", "Fiction", 1979),
    ("Veyi Padagalu", "Viswanatha Satyanarayana", "Fiction", 1934),
    ("Asamardhuni Jeevayatra", "Gopichand", "Philosophy", 1947),
    ("Chivaraku Migiledi", "Buchibabu", "Fiction", 1952),
    ("Barrister Parvateesam", "Mokkapati Narasimha Sastry", "Fiction", 1924),
    ("Kanyasulkam", "Gurajada Apparao", "Classic", 1892),
    ("Maidanam", "Chalam", "Romance", 1927),
    ("Maha Kavi Dhurjati", "Viswanatha Satyanarayana", "Biography", 1960),
    ("Gitanjali (Telugu Trans.)", "Chalam", "Poetry", 1930),
    ("Athadu Adavini Jayinchadu", "Kesava Reddy", "Fiction", 1984),
    ("Malgudi Kathalu (Telugu)", "R.K. Narayan", "Fiction", 1943),
    ("Anandamath (Telugu)", "Bankim Chandra Chattopadhyay", "History", 1882),
    ("Illalu", "Chalam", "Fiction", 1925),
    ("Ampasayya", "Naveen", "Fiction", 1969),
    ("Keelu Bommalu", "G.V. Krishna Rao", "Fiction", 1951),
    ("Andhra Puranam", "Madiki Singana", "History", 1400),
    ("Kala Rekhalu", "Naveen", "Fiction", 1996),
    ("Tulasi Dalam", "Yandamoori Veerendranath", "Thriller", 1980),
    ("Vennello Aadapilla", "Yandamoori Veerendranath", "Romance", 1990),
    ("Antarmukham", "Yandamoori Veerendranath", "Thriller", 1985),
    ("Abhilasha", "Yandamoori Veerendranath", "Thriller", 1982),
    ("Dabbu to the Power of Dabbu", "Yandamoori Veerendranath", "Fiction", 1990),
    ("Oka Yogi Atmakatha (Autobiography of a Yogi)", "Paramahansa Yogananda", "Biography", 1946),
    ("Ramarajyam", "Chalam", "Fiction", 1950),
    ("Nenoo Naa Desam", "Tanguturi Prakasam", "Biography", 1972),
    ("Yayati Charitamu", "Ponnaganti Telaganna", "Classic", 1570),
    ("Andhra Mahabharatam", "Nannayya", "Classic", 1000),
    ("Srimad Bhagavatam", "Potana", "Classic", 1450),
    ("Amrutham Kurisina Ratri", "Devarakonda Balagangadhara Tilak", "Poetry", 1968),
    ("Koyila Koosindi", "Mullapudi Venkata Ramana", "Fiction", 1970),
    ("Budugu", "Mullapudi Venkata Ramana", "Fiction", 1950),
    ("Koti Komachi", "Mullapudi Venkata Ramana", "Biography", 1980),
    ("Ramayana Kalpavrukshamu", "Viswanatha Satyanarayana", "Poetry", 1962),
    ("Ekaveera", "Viswanatha Satyanarayana", "Romance", 1931),
    ("Cheliyalikatta", "Viswanatha Satyanarayana", "Fiction", 1935),
    ("Kadambari", "Bana Bhatta", "Classic", 600),
    ("Panchatantram", "Vishnu Sharma", "Classic", 200),
    ("Raja Yogam", "Swami Vivekananda", "Philosophy", 1896),
    ("Kasi Majili Kathalu", "Madira Subbanna Deekshitulu", "Fiction", 1900),
    ("Siva Puranam", "Unknown", "Classic", 1000),
    ("Satyartha Prakash", "Dayananda Saraswati", "Philosophy", 1875),
    ("Agni Siragugal (Wings of Fire)", "A.P.J. Abdul Kalam", "Biography", 1999),
    ("Karpura Vasantharayalu", "C. Narayana Reddy", "Poetry", 1957),
    ("Viswambhara", "C. Narayana Reddy", "Poetry", 1980),
    ("Naa Godava", "Kaloji Narayana Rao", "Poetry", 1953),
    ("Agnidhara", "Dasarathi Krishnamacharya", "Poetry", 1949),
    ("Rudramadevi", "Oddiraju Sitaramachandra Rao", "History", 1950),
    ("Sri Madandhra Bhagavatam", "Bammera Potana", "Poetry", 1450),
    ("Andhra Jyothi", "Various", "Classic", 1960)
]

all_collections = [
    (hindi_books, 'hi'),
    (tamil_books, 'ta'),
    (telugu_books, 'te')
]

authors = {}
count_added = 0

for books_list, lang_code in all_collections:
    for title, author_name, cat_name, year in books_list:
        # Author
        author_id = authors.get(author_name)
        if not author_id:
            author = Author.query.filter_by(name=author_name).first()
            if not author:
                author = Author(name=author_name)
                db.session.add(author)
                db.session.flush()
            author_id = author.id
            authors[author_name] = author_id
        
        # Check if exists
        existing = Book.query.filter_by(title=title, language_id=langs.get(lang_code)).first()
        if not existing:
            count = Book.query.count() + 1
            book_code = f'BK-{count:05d}'
            
            # Use Placehold.co default cover, matching the library's aesthetics
            encoded_title = urllib.parse.quote(title)
            # Use a slightly different color based on language to add visual variety
            color = "1B2B4B"
            if lang_code == "hi": color = "2E7D5E" # Greenish
            elif lang_code == "ta": color = "8C2020" # Reddish
            elif lang_code == "te": color = "D4A853" # Goldish
            
            # Since Placehold.co supports multiple lines with + and %20, we just pass the encoded text
            cover_url = f"https://placehold.co/400x600/{color}/FFFFFF.png?font=playfair-display&text={encoded_title}"
            
            book = Book(
                book_code=book_code,
                isbn=f"978{random.randint(1000000000, 9999999999)}",
                title=title,
                author_id=author_id,
                publisher="Regional Publisher",
                category_id=cats.get(cat_name, cats.get('Fiction')),
                language_id=langs.get(lang_code),
                region_tag="India",
                edition="1st",
                copies_total=random.randint(2, 5),
                copies_available=0,
                description=f"A popular regional book titled '{title}'.",
                cover_image_url=cover_url,
                publication_year=year,
                pages=random.randint(120, 500),
                added_by=admin_id
            )
            book.copies_available = book.copies_total
            db.session.add(book)
            count_added += 1

db.session.commit()
print(f"Successfully added {count_added} regional books (Tamil, Hindi, Telugu) with beautiful placeholder covers.")
