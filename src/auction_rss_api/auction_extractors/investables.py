from typing import List
from urllib.parse import quote_plus

from auction_rss_api.models.auction import Auction
from auction_rss_api.models.auctionextractor import AuctionExtractorAsync


class Investables(AuctionExtractorAsync):
    @property
    def search_link(self) -> str:
        return f"https://www.investables.co.uk/?orderby=date&paged=1&s={quote_plus(self.search_term)}&post_type=product"

    @property
    def site_desc(self) -> str:
        return "Investables"

    async def fetch(self) -> list[dict]:
        url = f"https://www.investables.co.uk/wp-json/wc/store/v1/products?search={quote_plus(self.search_term)}&orderby=date&order=desc&per_page=100&page=1"

        page = await self.browser.new_page()
        try:
            async with page.expect_response(
                lambda r: (
                    r.url.startswith(url.split("?")[0])
                    and r.status == 200
                    and "application/json" in r.headers.get("content-type", "")
                ),
                timeout=60_000,
            ) as resp_info:
                await page.goto(url, wait_until="commit")

            response = await resp_info.value
            return await response.json()
        finally:
            await page.close()

    async def get_auctions(self) -> List[Auction]:
        data = await self.fetch()
        auctions = []

        for item in data:
            title = item["name"]
            unique_id = str(item["id"])
            link = item["permalink"]
            image_link = item["images"][0]["src"] if item.get("images") else None
            _price = f"{item['prices']['currency_symbol']}{int(item['prices']['price']) / 100:.2f}"
            description = f"{_price}\n\n{item['short_description']}\n\n{item['description']}"

            auctions.append(
                Auction(
                    auction_id=unique_id,
                    title=title,
                    link=link,
                    image_link=image_link,
                    description=description,
                )
            )

        return auctions
