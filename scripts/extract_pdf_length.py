import os
import re
import json
import glob
import argparse

import pymupdf
from tqdm import tqdm
from joblib import Parallel, delayed


def parse_pdf(pdf_path: str) -> dict[str, str | int]:
    filename = pdf_path.split(os.path.sep)[-1]

    try:
        pdf = pymupdf.open(pdf_path)
        total_pages = len(pdf)
        total_word_count = 0
        total_figures_count = 0
        total_drawings_count = 0

        for page in pdf:
            contents = page.get_text() or ""
            total_word_count += sum(1 for _ in re.finditer(r"[\w-]+", contents))
            total_figures_count += len(page.get_images())
            total_drawings_count += len(page.get_drawings())

        return {
            "file_name": filename,
            "pages": total_pages,
            "word_count": total_word_count,
            "figures": total_figures_count,
            "drawings": total_drawings_count,
        }
    except Exception:
        return {
            "file_name": filename,
            "pages": 0,
            "word_count": 0,
            "figures": 0,
            "drawings": 0,
        }


def main(args):
    with open(args.output_file, "w") as f:
        pdf_paths = glob.glob(args.input_path + "/*.pdf")
        parallel = Parallel(n_jobs=args.jobs, return_as="generator")
        output_generator = parallel(delayed(parse_pdf)(fp) for fp in pdf_paths)

        for result in tqdm(output_generator, total=len(pdf_paths)):
            json.dump(result, f)
            f.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_path", type=str, help="PDF directory")
    parser.add_argument("output_file", type=str, help="Output file")
    parser.add_argument("--jobs", type=int, help="Number of parallel jobs", default=8)

    main(parser.parse_args())
