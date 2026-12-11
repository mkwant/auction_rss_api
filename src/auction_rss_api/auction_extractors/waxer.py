from auction_rss_api.models.auctionextractor_shopify import ShopifySearchExtractor


class Waxer(ShopifySearchExtractor):
    warn_on_no_results: bool = False

    @property
    def domain(self) -> str:
        return "waxer.eu"

    @property
    def site_desc(self) -> str:
        return "Waxer"
