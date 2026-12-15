from typing import List

import httpx2
from bs4 import BeautifulSoup
from bs4.element import ResultSet

from auction_rss_api.models.auction import Auction
from auction_rss_api.models.auctionextractor import AuctionExtractor


class Discords(AuctionExtractor):
    @property
    def site_desc(self) -> str:
        return "Discords"

    @property
    def search_link(self) -> str:
        return f"https://discords.nl/search?type=product&q={self.search_term}&sort_by=created-descending"

    def _get_items(self) -> ResultSet:
        url = "https://discords.nl/search"
        params = {"type": "product", "q": self.search_term, "sort_by": "created-descending"}

        r = httpx2.get(url=url, params=params)
        r.raise_for_status()
        soup = BeautifulSoup(markup=r.content, features="html.parser")
        items = soup.select("div.product-item")
        return items

    def get_auctions(self) -> List[Auction]:
        items = []

        for item in self._get_items():
            item_id = item.select_one("input[name=id]")["value"]
            _product_info = item.select_one("a.product-item__title")
            item_url = "https://discords.nl" + _product_info["href"]
            title = _product_info.text.strip()

            try:
                _inventory = item.select_one("span.inventory").text.strip()
            except AttributeError:
                _inventory = ""
            _price = item.select_one("span.price").get_text(separator="|", strip=True).split("|")[1]
            description = "\n".join([_price, _inventory])

            try:
                image_url = f"https:{item.select_one('img:last-child')['src']}"
            except KeyError:
                image_url = f"https:{item.select_one('img')['src']}"
            image_url = image_url.split("?")[0]

            items.append(
                Auction(
                    auction_id=item_id,
                    description=description,
                    image_link=image_url,
                    link=item_url,
                    title=title,
                )
            )

        return items
