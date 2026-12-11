import datetime
import hashlib
import html
import json
from typing import List

import httpx2
from bs4 import BeautifulSoup

from auction_rss_api.models.auction import Auction
from auction_rss_api.models.auctionextractor import AuctionExtractor


def unescape(s: str) -> str:
    while (decoded := html.unescape(s)) != s:
        s = decoded
    return s


class Paard(AuctionExtractor):
    @property
    def search_link(self) -> str:
        return "https://www.paard.nl/event/"

    @property
    def site_desc(self) -> str:
        return "Paard"

    def get_auctions(self) -> List[Auction]:
        r = httpx2.get(self.search_link)
        r.raise_for_status()
        soup = BeautifulSoup(markup=r.text, features="html.parser")

        auctions = []

        events = soup.select("div.event")
        for event in events:
            data = json.loads(
                event.select_one('script[type="application/ld+json"]').text,
            )

            link = str(event.select_one("a")["href"])
            unique_id = hashlib.md5(link.encode()).hexdigest()
            image_link = str(event.select_one("div.show_mobile>img")["src"])

            _title = event.select_one("div.titles>h2.big").text.strip()

            _date = datetime.datetime.fromisoformat(data["startDate"])
            _location = unescape(data["location"]["name"])
            if _location:
                title = f"{_date:%a %Y-%m-%d} [{_location}]: {_title}"
            else:
                title = f"{_date:%a %Y-%m-%d}: {_title}"

            _flash = event.select_one("div.overlay").text.strip()
            if _flash and not any(x in _flash.lower() for x in ("meer info", "tickets", "koop tickets")):
                title += f" ({_flash.lower()})"

            description = event.select_one("p.micro").text.strip()

            auctions.append(
                Auction(
                    auction_id=unique_id,
                    title=title,
                    link=link,
                    image_link=image_link,
                    description=description,
                ),
            )

        return auctions
