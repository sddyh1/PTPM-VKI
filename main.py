from src.database import DatabaseRepository
from src.parser import ForumParser


def main():
    url = "https://habr.com/ru/articles/986284/comments/"
    parser = ForumParser()
    comments = parser.parse_page(url)
    repository = DatabaseRepository("habr_comments.sqlite3")
    try:
        parser.save_to_db(comments, repository)
    finally:
        repository.close()


if __name__ == "__main__":
    main()
