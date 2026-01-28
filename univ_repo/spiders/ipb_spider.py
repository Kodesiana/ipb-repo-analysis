from scrapy import Spider
from scrapy.http import HtmlResponse


class IPBV2Spider(Spider):
    name = "repository_ipb"
    allowed_domains = ["repository.ipb.ac.id"]
    start_urls = [
        "https://repository.ipb.ac.id/handle/123456789/27/recent-submissions",  # Dissertations
        # "https://repository.ipb.ac.id/handle/123456789/26/recent-submissions",  # Master Theses
        # "https://repository.ipb.ac.id/handle/123456789/25/recent-submissions",  # Undergraduate Theses
    ]

    @staticmethod
    def get_meta_all(response: HtmlResponse, key: str):
        return response.xpath(
            f"//td[text() = '{key}']/following-sibling::td/text()"
        ).getall()

    @staticmethod
    def get_meta_single(response: HtmlResponse, key: str):
        return response.xpath(
            f"//td[text() = '{key}']/following-sibling::td/text()"
        ).get()

    def parse(self, response: HtmlResponse):
        # parse single page
        if "show" in response.url:
            self.logger.info("Parsing page: %s", response.url)
            referer = response.request.headers.get("Referer").decode()
            type_from_referer = "dissertation" if "/27/" in referer else "thesis"

            # parse item data
            item_data = {
                "date_available": IPBV2Spider.get_meta_single(
                    response, "dc.date.available"
                ),
                "date_issued": IPBV2Spider.get_meta_single(response, "dc.date.issued"),
                "type": IPBV2Spider.get_meta_single(response, "dc.type")
                or type_from_referer,
                "title": IPBV2Spider.get_meta_single(response, "dc.title"),
                "abstract": IPBV2Spider.get_meta_single(
                    response, "dc.description.abstract"
                ),
                "language": IPBV2Spider.get_meta_single(response, "dc.language.iso"),
                "publisher": IPBV2Spider.get_meta_single(response, "dc.publisher"),
                "keywords": IPBV2Spider.get_meta_all(response, "dc.subject.keyword"),
                "author": IPBV2Spider.get_meta_all(response, "dc.contributor.author"),
                "advisor": IPBV2Spider.get_meta_all(response, "dc.contributor.advisor"),
                # attachments
                "attachments": [],
                "collections": [],
                # original URL
                "url": response.url,
            }

            # parse file attachments
            attachments = response.css(".file-wrapper")
            for att in attachments:
                file_url = response.urljoin(att.xpath("./div/a/@href").get())
                item_data["attachments"].append(
                    {
                        "name": att.xpath(
                            "./div/dl[contains(@class, 'file-metadata')]/dt[text()='Name:']/following-sibling::dd/text()"
                        ).get(),
                        "size": att.xpath(
                            "./div/dl[contains(@class, 'file-metadata')]/dt[text()='Size:']/following-sibling::dd/text()"
                        ).get(),
                        "format": att.xpath(
                            "./div/dl[contains(@class, 'file-metadata')]/dt[text()='Format:']/following-sibling::dd/text()"
                        ).get(),
                        "description": att.xpath(
                            "./div/dl[contains(@class, 'file-metadata')]/dt[text()='Description:']/following-sibling::dd/text()"
                        ).get(),
                        "url": file_url,
                    }
                )

            # parse collections
            collections = response.xpath("//ul[@class='ds-referenceSet-list']/li/a")
            for col in collections:
                item_data["collections"].append(
                    {
                        "name": col.xpath("text()").get(),
                        "url": col.xpath("@href").get(),
                    }
                )

            yield item_data

        # parse page list
        submission_paths = response.xpath("//ul//h4/a/@href").getall()
        for page_path in submission_paths:
            self.logger.info("Following publication: %s", page_path)
            yield response.follow(page_path + "?show=full")

        # parse next page
        paginator_link = response.xpath("//a[@class='next-page-link']/@href").get()
        if paginator_link is not None and len(paginator_link) > 0:
            self.logger.info("Following result page: %s", paginator_link)
            yield response.follow(paginator_link)
