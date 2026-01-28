import json
import argparse
from pathlib import Path
from urllib.parse import urlparse


def get_filename_from_url(url):
    parsed_url = urlparse(url)
    filename = Path(parsed_url.path).name

    return filename


def get_fulltext_url(attachments: list[dict[str, str]]):
    for d in attachments:
        desc = d.get("description", None)
        if desc is None:
            return d

        if "FULL" in desc.upper():
            return d

    return None


def iter_download_urls(input_file: str):
    with open(input_file, "r") as input_file:
        for line in input_file:
            data = json.loads(line)
            print("Processing title:", data["title"])

            if int(data["date_available"][:4]) < 2000:
                print("Publication date is less than 2000")
                continue

            attachment = get_fulltext_url(data["attachments"])
            if attachment is None:
                print("There is no fulltext available")
                continue

            yield attachment["url"]


def main(args):
    with open(args.output_path, "w") as output_file:
        for url in iter_download_urls(args.input_file):
            output_file.write(url + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=str, help="JSON IPB V2 scraping data")
    parser.add_argument("output_path", type=str, help="Output download links path")

    main(parser.parse_args())
