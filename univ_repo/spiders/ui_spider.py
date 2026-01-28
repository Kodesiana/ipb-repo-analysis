import urllib.parse

from scrapy import Spider
from scrapy.http import HtmlResponse


class RepositoryUiSpider(Spider):
    name = "repository_ui"
    allowed_domains = ["lib.ui.ac.id"]
    start_urls = [
        "https://lib.ui.ac.id/daftikol2?id=127",  # Disertasi Open
        # "https://lib.ui.ac.id/daftikol2?id=50", # Disertasi Membership
    ]

    def extract_field_from_query_uri(self, uri: list[str], field: str, many=False):
        buf = []
        for u in uri:
            if field in u:
                if many:
                    buf.append(u.split(":")[1].strip().strip('"'))
                else:
                    return u.split(":")[1].strip().strip('"')

        return buf

    def extract_language(self, selectors):
        for row in selectors:
            content = row.xpath("td/text()").getall()
            if len(content) > 1 and "Bahasa" in content[0]:
                return content[-1]

        return None

    def parse(self, response: HtmlResponse):
        # get all links
        links = response.xpath("//a/@href").getall()
        collection_name = self.extract_field_from_query_uri(links, "526")
        collection_url = urllib.parse.urljoin(
            response.url, f'hasilcari?query=526:"{collection_name}"'
        )
        title = response.xpath("//h1/text()").getall()[-1].strip().split("=")

        # parse single page
        if "detail" in response.url:
            yield {
                "url": response.url,
                "title": title[0].strip(),
                "title_en": title[1].strip(),
                "abstract": response.xpath("//div[@id='abstrak']/text()").get().strip(),
                "abstract_en": response.xpath("//div[@id='abstrak']/i/text()")
                .get()
                .strip(),
                "accepted": int(self.extract_field_from_query_uri(links, "260c")),
                "issued": int(self.extract_field_from_query_uri(links, "260c")),
                "description": "",
                "language": self.extract_language(response.xpath("//tr")),
                "publisher": self.extract_field_from_query_uri(links, "260b"),
                "subject": self.extract_field_from_query_uri(links, "653", many=True),
                "attachment_urls": "",
                "collection": collection_name,
                "collection_url": collection_url,
                "authors": [
                    *self.extract_field_from_query_uri(links, "100", many=True),
                    *self.extract_field_from_query_uri(links, "700", many=True),
                ],
            }

        # parse page list
        submission_paths = response.xpath(
            "//div[@class='judul-koleksi']/a/@href"
        ).getall()
        for page_path in submission_paths:
            self.logger.info("Following publication: %s", page_path)
            yield response.follow(page_path)

        # parse next page
        paginator_links = response.xpath("//a[@class='datakoleksi']/@href").getall()
        for page_path in paginator_links:
            self.logger.info("Following result page: %s", page_path)
            yield response.follow(page_path)
