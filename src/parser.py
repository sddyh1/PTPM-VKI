import requests
from bs4 import BeautifulSoup


class ForumParser:
    def parse_page(self, url: str):
        headers = {"User-Agent": "Lab5"}
        response = requests.get(url, headers=headers)
        page = BeautifulSoup(response.content, "lxml")

        comments = []
        for post in page.select(".tm-comment-thread__comment"):
            anchor = post.select_one('.tm-comment-thread__target[id^="comment_"]')
            author = post.select_one(".tm-user-info__username")
            message = post.select_one(".tm-comment__body-content")
            if anchor is None or author is None or message is None:
                continue

            comments.append({
                "id": int(anchor["id"].removeprefix("comment_")),
                "name": author.get_text(strip=True),
                "message": message.decode_contents().strip(),
            })
        return comments

    def save_to_db(self, parsed_data, repository):
        for comment in parsed_data:
            repository.add(comment["id"], comment["name"], comment["message"])
