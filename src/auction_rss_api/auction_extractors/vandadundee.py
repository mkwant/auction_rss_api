from urllib.parse import quote_plus

from auction_rss_api.models.auctionextractor_shopify import ShopifySearchExtractor


class VandaDundee(ShopifySearchExtractor):
    @property
    def site_desc(self) -> str:
        return "VandaDundee"

    @property
    def search_link(self) -> str:
        return f"https://{self.domain}/search?q={quote_plus(self.search_term)}&sort_by=created"

    @property
    def domain(self) -> str:
        return "shop.vandadundee.org"
