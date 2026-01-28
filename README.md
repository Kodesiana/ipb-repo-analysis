# IPB Repository Analysis

This repository contains the IPB Repository web scraping script, built using the most popular web scraping library, [Scrapy](https://www.scrapy.org/).

Its not just web scraping module, it also has some interesting sub-projects:

1. [What is the average dissertation length?](https://kodesiana.com/post/berapa-rata-rata-banyaknya-halaman-disertasi/)
2. IPB supervisor co-occurence network visualization

## Environment Setup

You need Python and I highly recommend using the [uv](https://docs.astral.sh/uv/) tool. Simply clone and `uv sync` the repo and you're good to go!

If you also want to run the web app, you can use the Python's built-in HTTP server: `python -m http.server` or you can also install NodeJS and use `wrangler` to deploy the app to Cloudflare Workers.

## License

This project is licensed under the Apache License 2.0.
