import unittest
from pathlib import Path
from unittest.mock import patch

from src.database import DatabaseRepository
from src.parser import ForumParser


class ParserTests(unittest.TestCase):
    def setUp(self):
        self.parser = ForumParser()
        self.url = "https://habr.com/ru/articles/986284/comments/"
        fixture = Path(__file__).parent / "fixtures" / "thread.html"
        self.html = fixture.read_bytes()

    @patch("src.parser.requests.get")
    def test_extracts_comment_ids_authors_and_html(self, mock_get):
        mock_get.return_value.content = self.html
        comments = self.parser.parse_page(self.url)

        self.assertEqual(comments, [
            {"id": 101, "name": "alice", "message": "Привет, <b>форум</b>!"},
            {"id": 102, "name": "bob", "message": 'Ответ с <a href="#comment_101">ссылкой</a>.'},
        ])
        self.assertEqual(mock_get.call_args.args, (self.url,))
        self.assertTrue(mock_get.call_args.kwargs["headers"]["User-Agent"])

    @patch("src.parser.requests.get")
    def test_saves_comments(self, mock_get):
        mock_get.return_value.content = self.html
        comments = self.parser.parse_page(self.url)
        repository = DatabaseRepository(":memory:")
        self.addCleanup(repository.close)

        self.parser.save_to_db(comments, repository)
        self.assertEqual(repository.get_by_id(101), comments[0])
        self.assertEqual(repository.get_by_id(102), comments[1])
